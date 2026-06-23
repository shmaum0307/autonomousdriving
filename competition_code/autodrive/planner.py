"""Mission planner and driving decisions."""

from __future__ import annotations

from dataclasses import dataclass
import time

from .config import Config, ParkingStepConfig
from .hardware import DriveCommand, LidarSectors, clamp_int
from .vision import CrosswalkObservation, LaneObservation, TrafficLightObservation


@dataclass
class SensorSnapshot:
    lane: LaneObservation
    light: TrafficLightObservation
    crosswalk: CrosswalkObservation
    lidar: LidarSectors
    timestamp_s: float


@dataclass
class ControlOutput:
    command: DriveCommand
    phase: str
    reason: str
    done: bool = False


class MissionPlanner:
    """Combines lane following with mission-specific overrides."""

    VALID_MODES = {"time_trial", "obstacle", "traffic_light", "parking", "full_mission"}

    def __init__(
        self,
        config: Config,
        *,
        mode: str = "full_mission",
        parking_slot: int = 1,
    ) -> None:
        if mode not in self.VALID_MODES:
            raise ValueError(f"Unknown mode {mode!r}. Use one of {sorted(self.VALID_MODES)}")
        self.config = config
        self.mode = mode
        self.parking_slot = parking_slot
        self._last_lane_seen_s: float | None = None
        self._last_steer = 0.0
        self._red_count = 0
        self._green_count = 0
        self._traffic_stopped = False
        self._green_release_at: float | None = None
        self._parking_started_at: float | None = None
        self._parking_steps = self._build_parking_steps()

    def decide(self, snapshot: SensorSnapshot) -> ControlOutput:
        now = snapshot.timestamp_s

        if self.mode == "parking":
            return self._parking_decision(now)

        traffic_output = self._traffic_override(snapshot)
        if traffic_output is not None:
            return traffic_output

        obstacle_output = self._obstacle_override(snapshot)
        if obstacle_output is not None:
            return obstacle_output

        return self._lane_follow(snapshot)

    def _lane_follow(self, snapshot: SensorSnapshot) -> ControlOutput:
        drive = self.config.drive
        lane = snapshot.lane
        now = snapshot.timestamp_s

        if lane.confidence >= drive.min_confidence_to_drive:
            self._last_lane_seen_s = now
            self._last_steer = lane.steering
            speed = drive.base_speed
            reason = "lane follow"
        else:
            missing_for = float("inf") if self._last_lane_seen_s is None else now - self._last_lane_seen_s
            if missing_for > drive.no_lane_stop_after_s:
                return ControlOutput(
                    command=DriveCommand(0, 0, 0, drive.command_interval_ms, tag="no_lane_stop"),
                    phase=self.mode,
                    reason="lane lost",
                )
            speed = drive.slow_speed
            reason = "lane weak, using last steering"

        command = self._steering_to_command(speed, self._last_steer, tag="lane")
        return ControlOutput(command=command, phase=self.mode, reason=reason)

    def _steering_to_command(self, speed: int, steering: float, *, tag: str) -> DriveCommand:
        drive = self.config.drive
        steering = max(-1.0, min(1.0, steering))
        steer_target = clamp_int(steering * drive.steering_gain, -100, 100)
        differential = clamp_int(steering * drive.differential_gain, -80, 80)
        left = clamp_int(speed - differential, -drive.max_speed, drive.max_speed)
        right = clamp_int(speed + differential, -drive.max_speed, drive.max_speed)
        return DriveCommand(
            left=left,
            right=right,
            steer=steer_target,
            duration_ms=drive.command_interval_ms,
            tag=tag,
        )

    def _obstacle_override(self, snapshot: SensorSnapshot) -> ControlOutput | None:
        if self.mode not in {"obstacle", "full_mission"}:
            return None
        lidar = snapshot.lidar
        if lidar.front_mm is None:
            return None
        cfg = self.config.lidar
        drive = self.config.drive

        if lidar.front_mm <= cfg.stop_distance_mm:
            return ControlOutput(
                command=DriveCommand(0, 0, 0, drive.command_interval_ms, tag="obstacle_stop"),
                phase="obstacle",
                reason=f"front obstacle {lidar.front_mm:.0f}mm",
            )

        if lidar.front_mm <= cfg.caution_distance_mm:
            steer = self._avoidance_steer(lidar)
            command = self._steering_to_command(drive.slow_speed, steer, tag="obstacle_avoid")
            return ControlOutput(
                command=command,
                phase="obstacle",
                reason=f"avoid obstacle {lidar.front_mm:.0f}mm",
            )

        return None

    @staticmethod
    def _avoidance_steer(lidar: LidarSectors) -> float:
        left = lidar.left_mm if lidar.left_mm is not None else 9999.0
        right = lidar.right_mm if lidar.right_mm is not None else 9999.0
        if left > right + 80:
            return -0.72
        if right > left + 80:
            return 0.72
        return 0.55

    def _traffic_override(self, snapshot: SensorSnapshot) -> ControlOutput | None:
        if self.mode not in {"traffic_light", "full_mission"}:
            return None

        light = snapshot.light
        now = snapshot.timestamp_s
        cfg = self.config.traffic_light
        drive = self.config.drive
        stop_color = light.state == "red" or (cfg.stop_on_yellow and light.state == "yellow")
        reliable_stop_color = stop_color and light.confidence >= 0.18
        reliable_green = light.state == "green" and light.confidence >= 0.18

        if reliable_stop_color:
            self._red_count += 1
            self._green_count = 0
        elif reliable_green:
            self._green_count += 1
            self._red_count = 0
        else:
            self._green_count = max(0, self._green_count - 1)
            self._red_count = max(0, self._red_count - 1)

        should_stop_for_light = self._red_count >= cfg.red_confirm_frames
        should_stop_for_crosswalk = snapshot.crosswalk.detected and not reliable_green

        if should_stop_for_light or should_stop_for_crosswalk:
            self._traffic_stopped = True
            self._green_release_at = None
            return ControlOutput(
                command=DriveCommand(0, 0, 0, drive.command_interval_ms, tag="traffic_stop"),
                phase="traffic_light",
                reason="red/yellow light or crosswalk stop zone",
            )

        if self._traffic_stopped:
            if self._green_count >= cfg.green_confirm_frames:
                if self._green_release_at is None:
                    self._green_release_at = now + cfg.launch_after_green_s
                if now >= self._green_release_at:
                    self._traffic_stopped = False
                    self._green_release_at = None
                    return None
            return ControlOutput(
                command=DriveCommand(0, 0, 0, drive.command_interval_ms, tag="wait_green"),
                phase="traffic_light",
                reason="waiting for confirmed green light",
            )

        return None

    def _build_parking_steps(self) -> list[ParkingStepConfig]:
        steps = []
        mirror = self.config.parking.mirror_for_slot and self.parking_slot in {2, 4}
        for step in self.config.parking.steps:
            steer = -step.steer if mirror else step.steer
            steps.append(
                ParkingStepConfig(
                    name=step.name,
                    left=step.left,
                    right=step.right,
                    steer=steer,
                    duration_s=step.duration_s,
                )
            )
        return steps

    def _parking_decision(self, now: float) -> ControlOutput:
        drive = self.config.drive
        if self._parking_started_at is None:
            self._parking_started_at = now
        elapsed = now - self._parking_started_at
        cursor = 0.0

        for step in self._parking_steps:
            next_cursor = cursor + step.duration_s
            if elapsed <= next_cursor:
                return ControlOutput(
                    command=DriveCommand(
                        left=step.left,
                        right=step.right,
                        steer=step.steer,
                        duration_ms=drive.command_interval_ms,
                        tag=f"parking:{step.name}",
                    ),
                    phase="parking",
                    reason=step.name,
                    done=False,
                )
            cursor = next_cursor

        return ControlOutput(
            command=DriveCommand(0, 0, 0, drive.command_interval_ms, tag="parking_done"),
            phase="parking",
            reason="parking sequence done",
            done=True,
        )


def make_snapshot(
    lane: LaneObservation | None = None,
    light: TrafficLightObservation | None = None,
    crosswalk: CrosswalkObservation | None = None,
    lidar: LidarSectors | None = None,
    timestamp_s: float | None = None,
) -> SensorSnapshot:
    return SensorSnapshot(
        lane=lane or LaneObservation(),
        light=light or TrafficLightObservation(),
        crosswalk=crosswalk or CrosswalkObservation(),
        lidar=lidar or LidarSectors(),
        timestamp_s=time.monotonic() if timestamp_s is None else timestamp_s,
    )
