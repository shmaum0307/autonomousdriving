"""Command-line runner for the competition car."""

from __future__ import annotations

import argparse
import signal
import time
from pathlib import Path

from .config import load_config
from .hardware import ArduinoDrive, CameraStream, LidarMonitor
from .planner import MissionPlanner, make_snapshot
from .vision import CrosswalkDetector, LaneDetector, TrafficLightDetector, draw_debug


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the SKKU autonomous driving controller.")
    parser.add_argument("--config", type=Path, help="JSON config file")
    parser.add_argument(
        "--mode",
        choices=sorted(MissionPlanner.VALID_MODES),
        default="full_mission",
        help="Competition mode to run",
    )
    parser.add_argument("--arduino-port", help="Override Arduino serial port")
    parser.add_argument("--lidar-port", help="Override RPLidar serial port")
    parser.add_argument("--camera-index", type=int, help="Override camera index")
    parser.add_argument("--parking-slot", type=int, default=1, choices=[1, 2, 3, 4])
    parser.add_argument("--duration", type=float, default=0.0, help="Stop after N seconds; 0 means no limit")
    parser.add_argument("--dry-run", action="store_true", help="Do not open motors/sensors")
    parser.add_argument("--no-camera", action="store_true", help="Run without a camera frame")
    parser.add_argument("--no-lidar", action="store_true", help="Disable LiDAR")
    parser.add_argument("--show", action="store_true", help="Show debug camera window")
    parser.add_argument("--image", type=Path, help="Use one image repeatedly instead of camera")
    parser.add_argument("--no-start-wait", action="store_true", help="Start immediately")
    return parser


class StopFlag:
    def __init__(self) -> None:
        self.stop = False

    def handler(self, *_args: object) -> None:
        self.stop = True


def run(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    if args.arduino_port:
        config.ports.arduino = args.arduino_port
    if args.lidar_port:
        config.ports.lidar = args.lidar_port
    if args.camera_index is not None:
        config.camera.index = args.camera_index
    if args.no_lidar:
        config.lidar.enabled = False

    flag = StopFlag()
    signal.signal(signal.SIGINT, flag.handler)
    signal.signal(signal.SIGTERM, flag.handler)

    lane_detector = LaneDetector(config.vision)
    light_detector = TrafficLightDetector(config.vision)
    crosswalk_detector = CrosswalkDetector(config.vision)
    planner = MissionPlanner(config, mode=args.mode, parking_slot=args.parking_slot)

    static_frame = None
    if args.image is not None:
        import cv2

        static_frame = cv2.imread(str(args.image))
        if static_frame is None:
            raise FileNotFoundError(f"Could not read image: {args.image}")

    camera_disabled = args.no_camera or static_frame is not None
    camera_dry = args.dry_run or camera_disabled
    lidar_dry = args.dry_run or not config.lidar.enabled

    if not args.no_start_wait and not args.dry_run:
        input("Place the car at the start line. Press Enter on the start signal...")
    if config.drive.start_delay_s > 0:
        time.sleep(config.drive.start_delay_s)

    start = time.monotonic()
    last_status = 0.0
    last_command_at = 0.0

    with ArduinoDrive(
        config.ports.arduino,
        config.ports.baudrate,
        dry_run=args.dry_run,
    ) as drive, LidarMonitor(
        config.ports.lidar,
        enabled=config.lidar.enabled,
        dry_run=lidar_dry,
        scan_buffer_size=config.lidar.scan_buffer_size,
        front_sector=config.lidar.front_sector_deg,
        left_sector=config.lidar.left_sector_deg,
        right_sector=config.lidar.right_sector_deg,
    ) as lidar, CameraStream(
        config.camera.index,
        width=config.camera.width,
        height=config.camera.height,
        fps=config.camera.fps,
        use_dshow=config.camera.use_dshow,
        flip=config.camera.flip,
        dry_run=camera_dry,
    ) as camera:
        while not flag.stop:
            now = time.monotonic()
            if args.duration and now - start >= args.duration:
                break

            if static_frame is not None:
                ok, frame = True, static_frame.copy()
            elif args.no_camera:
                ok, frame = True, None
            else:
                ok, frame = camera.read()
            if not ok:
                frame = None

            lane = lane_detector.detect(frame)
            light = light_detector.detect(frame)
            crosswalk = crosswalk_detector.detect(frame)
            sectors = lidar.sectors()
            snapshot = make_snapshot(lane, light, crosswalk, sectors, now)
            output = planner.decide(snapshot)

            if now - last_command_at >= config.drive.command_interval_ms / 1000.0:
                drive.drive(output.command, max_speed=config.drive.max_speed)
                last_command_at = now

            if args.show and frame is not None:
                import cv2

                debug = draw_debug(frame, lane, light, crosswalk, f"{output.phase}:{output.reason}")
                cv2.imshow("autodrive", debug)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

            if now - last_status >= 0.5:
                front = "none" if sectors.front_mm is None else f"{sectors.front_mm:.0f}mm"
                print(
                    f"{output.phase:13s} {output.reason:34s} "
                    f"cmd=({output.command.left:+4d},{output.command.right:+4d},"
                    f"{output.command.steer:+4d}) lane={lane.confidence:.2f} front={front}"
                )
                last_status = now

            if output.done:
                break
            time.sleep(0.005)

    if args.show:
        import cv2

        cv2.destroyAllWindows()
    return 0


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
