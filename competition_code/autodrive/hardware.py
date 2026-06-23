"""Hardware adapters for Arduino, camera, and LiDAR."""

from __future__ import annotations

from dataclasses import dataclass
import math
import platform
import threading
import time
from typing import Iterable

import numpy as np


def clamp_int(value: float, low: int, high: int) -> int:
    return int(max(low, min(high, round(value))))


@dataclass(frozen=True)
class DriveCommand:
    left: int = 0
    right: int = 0
    steer: int = 0
    duration_ms: int = 120
    tag: str = ""

    def bounded(self, max_speed: int = 255) -> "DriveCommand":
        max_speed = max(0, min(255, max_speed))
        return DriveCommand(
            left=clamp_int(self.left, -max_speed, max_speed),
            right=clamp_int(self.right, -max_speed, max_speed),
            steer=clamp_int(self.steer, -100, 100),
            duration_ms=clamp_int(self.duration_ms, 20, 2000),
            tag=self.tag,
        )

    def as_serial_line(self) -> str:
        cmd = self.bounded()
        return f"D {cmd.left} {cmd.right} {cmd.steer} {cmd.duration_ms}\n"


class ArduinoDrive:
    """Small line-based client for the companion Arduino firmware."""

    def __init__(
        self,
        port: str,
        baudrate: int = 9600,
        *,
        dry_run: bool = False,
        timeout_s: float = 0.2,
        warmup_s: float = 2.0,
    ) -> None:
        self.port = port
        self.baudrate = baudrate
        self.dry_run = dry_run
        self.timeout_s = timeout_s
        self.warmup_s = warmup_s
        self._serial = None
        self._last_line = ""

    def __enter__(self) -> "ArduinoDrive":
        self.open()
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    @property
    def last_line(self) -> str:
        return self._last_line

    def open(self) -> None:
        if self.dry_run:
            print(f"[DRY] Arduino {self.port} @ {self.baudrate}")
            return
        import serial

        self._serial = serial.Serial(self.port, self.baudrate, timeout=self.timeout_s)
        time.sleep(self.warmup_s)
        self.stop()

    def close(self) -> None:
        try:
            self.stop()
        finally:
            if self._serial is not None:
                self._serial.close()
                self._serial = None

    def send_line(self, line: str) -> str:
        self._last_line = line.strip()
        if self.dry_run:
            print(f"[DRY] -> {self._last_line}")
            return "DRY"
        if self._serial is None:
            raise RuntimeError("Arduino serial port is not open")

        self._serial.write(line.encode("ascii"))
        self._serial.flush()
        try:
            response = self._serial.readline().decode("ascii", errors="replace").strip()
        except Exception:
            response = ""
        return response

    def drive(self, command: DriveCommand, max_speed: int = 255) -> str:
        return self.send_line(command.bounded(max_speed).as_serial_line())

    def stop(self) -> str:
        return self.send_line("STOP\n")

    def ping(self) -> str:
        return self.send_line("PING\n")


@dataclass
class LidarSectors:
    front_mm: float | None = None
    left_mm: float | None = None
    right_mm: float | None = None
    sample_count: int = 0
    age_s: float = math.inf


def _angle_in_sector(angle: float, sector: tuple[int, int]) -> bool:
    start, end = sector
    angle = angle % 360
    start = start % 360
    end = end % 360
    if start <= end:
        return start <= angle <= end
    return angle >= start or angle <= end


def sector_min(scan: np.ndarray, sector: tuple[int, int]) -> float | None:
    if scan.size == 0:
        return None
    angles = scan[:, 0]
    distances = scan[:, 1]
    mask = np.array([_angle_in_sector(float(angle), sector) for angle in angles])
    valid = distances[mask]
    valid = valid[valid > 0]
    if valid.size == 0:
        return None
    return float(np.min(valid))


class LidarMonitor:
    """Threaded RPLidar reader that keeps the newest sector distances."""

    def __init__(
        self,
        port: str,
        *,
        enabled: bool = True,
        dry_run: bool = False,
        scan_buffer_size: int = 3000,
        front_sector: tuple[int, int] = (335, 25),
        left_sector: tuple[int, int] = (260, 335),
        right_sector: tuple[int, int] = (25, 100),
    ) -> None:
        self.port = port
        self.enabled = enabled
        self.dry_run = dry_run or not enabled
        self.scan_buffer_size = scan_buffer_size
        self.front_sector = front_sector
        self.left_sector = left_sector
        self.right_sector = right_sector
        self._lidar = None
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._lock = threading.Lock()
        self._sectors = LidarSectors()
        self._last_update = 0.0
        self._error: Exception | None = None

    def __enter__(self) -> "LidarMonitor":
        self.start()
        return self

    def __exit__(self, *_exc: object) -> None:
        self.stop()

    @property
    def error(self) -> Exception | None:
        return self._error

    def start(self) -> None:
        if self.dry_run:
            return
        from rplidar import RPLidar

        self._lidar = RPLidar(self.port)
        self._thread = threading.Thread(target=self._read_loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=1.5)
            self._thread = None
        if self._lidar is not None:
            try:
                self._lidar.stop()
                self._lidar.stop_motor()
                self._lidar.disconnect()
            finally:
                self._lidar = None

    def sectors(self) -> LidarSectors:
        with self._lock:
            sectors = LidarSectors(
                front_mm=self._sectors.front_mm,
                left_mm=self._sectors.left_mm,
                right_mm=self._sectors.right_mm,
                sample_count=self._sectors.sample_count,
                age_s=time.monotonic() - self._last_update if self._last_update else math.inf,
            )
        return sectors

    def _read_loop(self) -> None:
        scan_list: list[tuple[float, float, float]] = []
        try:
            iterator: Iterable[tuple[bool, int, float, float]] = self._lidar.iter_measures(
                "normal", self.scan_buffer_size
            )
            for new_scan, quality, angle, distance in iterator:
                if self._stop_event.is_set():
                    break
                if new_scan and len(scan_list) > 10:
                    scan = np.array(scan_list, dtype=float)[:, 1:]
                    sectors = LidarSectors(
                        front_mm=sector_min(scan, self.front_sector),
                        left_mm=sector_min(scan, self.left_sector),
                        right_mm=sector_min(scan, self.right_sector),
                        sample_count=len(scan),
                        age_s=0.0,
                    )
                    with self._lock:
                        self._sectors = sectors
                        self._last_update = time.monotonic()
                    scan_list = []
                if quality > 0 and distance > 0:
                    scan_list.append((quality, angle, distance))
        except Exception as exc:  # pragma: no cover - needs real device
            self._error = exc


class CameraStream:
    def __init__(
        self,
        index: int = 0,
        *,
        width: int = 640,
        height: int = 480,
        fps: int = 30,
        use_dshow: bool = True,
        flip: bool = False,
        dry_run: bool = False,
    ) -> None:
        self.index = index
        self.width = width
        self.height = height
        self.fps = fps
        self.use_dshow = use_dshow
        self.flip = flip
        self.dry_run = dry_run
        self._cap = None

    def __enter__(self) -> "CameraStream":
        self.open()
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    def open(self) -> None:
        if self.dry_run:
            return
        import cv2

        backend = 0
        if self.use_dshow and platform.system().lower().startswith("win"):
            backend = cv2.CAP_DSHOW
        self._cap = cv2.VideoCapture(self.index + backend)
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self._cap.set(cv2.CAP_PROP_FPS, self.fps)
        if not self._cap.isOpened():
            raise RuntimeError(f"Camera {self.index} could not be opened")

    def read(self) -> tuple[bool, np.ndarray | None]:
        if self.dry_run:
            frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
            return True, frame
        if self._cap is None:
            raise RuntimeError("Camera stream is not open")
        ok, frame = self._cap.read()
        if ok and self.flip:
            import cv2

            frame = cv2.flip(frame, 1)
        return bool(ok), frame

    def close(self) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None
