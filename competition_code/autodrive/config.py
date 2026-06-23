"""Configuration objects for the competition runner.

The defaults match the training material where possible. Hardware-specific
values are intentionally centralized here so the competition-day laptop can
change ports, pins, and thresholds without touching the driving logic.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field, is_dataclass
import json
from pathlib import Path
from typing import Any, Mapping


@dataclass
class PortConfig:
    arduino: str = "COM7"
    lidar: str = "COM4"
    baudrate: int = 9600


@dataclass
class CameraConfig:
    index: int = 0
    width: int = 640
    height: int = 480
    fps: int = 30
    use_dshow: bool = True
    flip: bool = False


@dataclass
class DriveConfig:
    base_speed: int = 92
    slow_speed: int = 58
    reverse_speed: int = 70
    max_speed: int = 145
    min_confidence_to_drive: float = 0.12
    steering_gain: float = 82.0
    differential_gain: float = 34.0
    command_interval_ms: int = 80
    no_lane_stop_after_s: float = 1.4
    start_delay_s: float = 0.0


@dataclass
class LidarConfig:
    enabled: bool = True
    front_sector_deg: tuple[int, int] = (335, 25)
    left_sector_deg: tuple[int, int] = (260, 335)
    right_sector_deg: tuple[int, int] = (25, 100)
    stop_distance_mm: int = 290
    caution_distance_mm: int = 560
    clear_distance_mm: int = 740
    scan_buffer_size: int = 3000


@dataclass
class VisionConfig:
    lane_roi_top: float = 0.46
    lane_roi_bottom: float = 1.0
    min_lane_pixels: int = 120
    white_v_min: int = 145
    white_s_max: int = 100
    yellow_h_min: int = 15
    yellow_h_max: int = 42
    yellow_s_min: int = 80
    traffic_min_area: int = 120
    traffic_roi_top: float = 0.0
    traffic_roi_bottom: float = 0.62
    crosswalk_roi_top: float = 0.55
    crosswalk_min_stripes: int = 3


@dataclass
class TrafficLightConfig:
    stop_on_yellow: bool = True
    green_confirm_frames: int = 2
    red_confirm_frames: int = 2
    crosswalk_stop_hold_s: float = 0.7
    launch_after_green_s: float = 0.15


@dataclass
class ParkingStepConfig:
    name: str
    left: int
    right: int
    steer: int
    duration_s: float


@dataclass
class ParkingConfig:
    enabled: bool = True
    hold_s: float = 3.5
    mirror_for_slot: bool = True
    steps: list[ParkingStepConfig] = field(
        default_factory=lambda: [
            ParkingStepConfig("align_forward", 62, 62, 0, 0.55),
            ParkingStepConfig("reverse_entry", -70, -70, -88, 1.25),
            ParkingStepConfig("reverse_straighten", -55, -55, 64, 0.72),
            ParkingStepConfig("hold_in_space", 0, 0, 0, 3.5),
            ParkingStepConfig("exit_forward", 74, 74, 72, 0.92),
            ParkingStepConfig("exit_straight", 78, 78, 0, 0.8),
        ]
    )


@dataclass
class Config:
    ports: PortConfig = field(default_factory=PortConfig)
    camera: CameraConfig = field(default_factory=CameraConfig)
    drive: DriveConfig = field(default_factory=DriveConfig)
    lidar: LidarConfig = field(default_factory=LidarConfig)
    vision: VisionConfig = field(default_factory=VisionConfig)
    traffic_light: TrafficLightConfig = field(default_factory=TrafficLightConfig)
    parking: ParkingConfig = field(default_factory=ParkingConfig)


def _coerce_tuple(value: Any) -> Any:
    if isinstance(value, list):
        return tuple(value)
    return value


def _update_dataclass(target: Any, values: Mapping[str, Any]) -> Any:
    for key, value in values.items():
        if not hasattr(target, key):
            raise KeyError(f"Unknown config key: {key}")
        current = getattr(target, key)
        if is_dataclass(current) and isinstance(value, Mapping):
            _update_dataclass(current, value)
        elif isinstance(current, list) and key == "steps":
            setattr(target, key, [ParkingStepConfig(**item) for item in value])
        else:
            setattr(target, key, _coerce_tuple(value))
    return target


def load_config(path: str | Path | None = None) -> Config:
    config = Config()
    if path is None:
        return config

    with Path(path).open("r", encoding="utf-8") as fp:
        values = json.load(fp)
    _update_dataclass(config, values)
    return config


def dump_config(config: Config, path: str | Path) -> None:
    with Path(path).open("w", encoding="utf-8") as fp:
        json.dump(asdict(config), fp, indent=2)
        fp.write("\n")
