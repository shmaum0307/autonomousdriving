"""OpenCV-based lane, traffic-light, and crosswalk detection."""

from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np

from .config import VisionConfig


@dataclass
class LaneObservation:
    steering: float = 0.0
    confidence: float = 0.0
    center_x: float | None = None
    frame_width: int = 0
    frame_height: int = 0
    mask_pixels: int = 0
    message: str = "no frame"


@dataclass
class TrafficLightObservation:
    state: str = "unknown"
    confidence: float = 0.0
    center: tuple[int, int] | None = None
    area: float = 0.0


@dataclass
class CrosswalkObservation:
    detected: bool = False
    confidence: float = 0.0
    stripe_count: int = 0


def _cv2():
    import cv2

    return cv2


class LaneDetector:
    def __init__(self, config: VisionConfig) -> None:
        self.config = config

    def detect(self, frame: np.ndarray | None) -> LaneObservation:
        if frame is None:
            return LaneObservation(message="no frame")
        cv2 = _cv2()
        height, width = frame.shape[:2]
        y0 = int(height * self.config.lane_roi_top)
        y1 = int(height * self.config.lane_roi_bottom)
        roi = frame[y0:y1, :]
        if roi.size == 0:
            return LaneObservation(frame_width=width, frame_height=height, message="empty roi")

        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        white = cv2.inRange(
            hsv,
            np.array([0, 0, self.config.white_v_min], dtype=np.uint8),
            np.array([179, self.config.white_s_max, 255], dtype=np.uint8),
        )
        yellow = cv2.inRange(
            hsv,
            np.array(
                [self.config.yellow_h_min, self.config.yellow_s_min, 60],
                dtype=np.uint8,
            ),
            np.array([self.config.yellow_h_max, 255, 255], dtype=np.uint8),
        )
        mask = cv2.bitwise_or(white, yellow)
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

        mask_pixels = int(np.count_nonzero(mask))
        if mask_pixels < self.config.min_lane_pixels:
            return LaneObservation(
                steering=0.0,
                confidence=0.0,
                frame_width=width,
                frame_height=height,
                mask_pixels=mask_pixels,
                message="not enough lane pixels",
            )

        center_x = self._weighted_lane_center(mask)
        if center_x is None:
            return LaneObservation(
                frame_width=width,
                frame_height=height,
                mask_pixels=mask_pixels,
                message="lane center unavailable",
            )

        normalized_error = (center_x - (width / 2.0)) / max(width / 2.0, 1.0)
        confidence = min(1.0, mask_pixels / max(width * roi.shape[0] * 0.10, 1.0))
        line_bonus = self._line_support(mask)
        confidence = min(1.0, confidence * 0.75 + line_bonus * 0.25)
        return LaneObservation(
            steering=max(-1.0, min(1.0, normalized_error)),
            confidence=float(confidence),
            center_x=float(center_x),
            frame_width=width,
            frame_height=height,
            mask_pixels=mask_pixels,
            message="ok",
        )

    @staticmethod
    def _weighted_lane_center(mask: np.ndarray) -> float | None:
        height, width = mask.shape[:2]
        weights = np.linspace(0.35, 1.0, height, dtype=np.float32).reshape(height, 1)
        weighted = mask.astype(np.float32) * weights
        moments = _cv2().moments(weighted)
        if moments["m00"] <= 0:
            return None
        center_x = moments["m10"] / moments["m00"]
        return max(0.0, min(float(width - 1), float(center_x)))

    @staticmethod
    def _line_support(mask: np.ndarray) -> float:
        cv2 = _cv2()
        edges = cv2.Canny(mask, 60, 160)
        lines = cv2.HoughLinesP(
            edges,
            rho=1,
            theta=np.pi / 180,
            threshold=30,
            minLineLength=30,
            maxLineGap=18,
        )
        if lines is None:
            return 0.0
        useful = 0
        for line in lines[:24]:
            x1, y1, x2, y2 = line[0]
            if abs(y2 - y1) < 10:
                continue
            angle = abs(math.degrees(math.atan2(y2 - y1, x2 - x1)))
            if 20 <= angle <= 160:
                useful += 1
        return min(1.0, useful / 8.0)


class TrafficLightDetector:
    def __init__(self, config: VisionConfig) -> None:
        self.config = config

    def detect(self, frame: np.ndarray | None) -> TrafficLightObservation:
        if frame is None:
            return TrafficLightObservation()
        cv2 = _cv2()
        height, _width = frame.shape[:2]
        y0 = int(height * self.config.traffic_roi_top)
        y1 = int(height * self.config.traffic_roi_bottom)
        roi = frame[y0:y1, :]
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

        masks = {
            "red": cv2.bitwise_or(
                cv2.inRange(hsv, np.array([0, 80, 80]), np.array([10, 255, 255])),
                cv2.inRange(hsv, np.array([170, 80, 80]), np.array([179, 255, 255])),
            ),
            "yellow": cv2.inRange(hsv, np.array([15, 90, 90]), np.array([38, 255, 255])),
            "green": cv2.inRange(hsv, np.array([42, 70, 70]), np.array([92, 255, 255])),
        }

        best = TrafficLightObservation()
        kernel = np.ones((5, 5), np.uint8)
        for state, mask in masks.items():
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for contour in contours:
                area = float(cv2.contourArea(contour))
                if area < self.config.traffic_min_area:
                    continue
                perimeter = float(cv2.arcLength(contour, True))
                circularity = 0.0
                if perimeter > 0:
                    circularity = 4.0 * math.pi * area / (perimeter * perimeter)
                if circularity < 0.25:
                    continue
                moments = cv2.moments(contour)
                if moments["m00"] == 0:
                    continue
                cx = int(moments["m10"] / moments["m00"])
                cy = int(moments["m01"] / moments["m00"]) + y0
                confidence = min(1.0, (area / 900.0) * max(circularity, 0.35))
                if confidence > best.confidence:
                    best = TrafficLightObservation(
                        state=state,
                        confidence=float(confidence),
                        center=(cx, cy),
                        area=area,
                    )
        return best


class CrosswalkDetector:
    def __init__(self, config: VisionConfig) -> None:
        self.config = config

    def detect(self, frame: np.ndarray | None) -> CrosswalkObservation:
        if frame is None:
            return CrosswalkObservation()
        cv2 = _cv2()
        height, width = frame.shape[:2]
        y0 = int(height * self.config.crosswalk_roi_top)
        roi = frame[y0:, :]
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(
            hsv,
            np.array([0, 0, self.config.white_v_min], dtype=np.uint8),
            np.array([179, self.config.white_s_max, 255], dtype=np.uint8),
        )
        kernel = np.ones((3, 11), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        stripe_count = 0
        for contour in contours:
            x, _y, w, h = cv2.boundingRect(contour)
            if w < width * 0.22:
                continue
            if h > roi.shape[0] * 0.35:
                continue
            aspect = w / max(h, 1)
            if aspect >= 4.0 and x < width * 0.95:
                stripe_count += 1

        confidence = min(1.0, stripe_count / max(self.config.crosswalk_min_stripes, 1))
        return CrosswalkObservation(
            detected=stripe_count >= self.config.crosswalk_min_stripes,
            confidence=float(confidence),
            stripe_count=stripe_count,
        )


def draw_debug(
    frame: np.ndarray,
    lane: LaneObservation,
    light: TrafficLightObservation,
    crosswalk: CrosswalkObservation,
    text: str,
) -> np.ndarray:
    cv2 = _cv2()
    out = frame.copy()
    h, w = out.shape[:2]
    if lane.center_x is not None:
        cv2.line(out, (int(lane.center_x), int(h * 0.55)), (int(lane.center_x), h), (0, 255, 255), 2)
    cv2.line(out, (w // 2, int(h * 0.55)), (w // 2, h), (255, 255, 255), 1)
    if light.center is not None:
        color = {"red": (0, 0, 255), "green": (0, 255, 0), "yellow": (0, 255, 255)}.get(
            light.state, (255, 255, 255)
        )
        cv2.circle(out, light.center, 18, color, 2)
    overlay = (
        f"lane={lane.steering:+.2f}/{lane.confidence:.2f} "
        f"light={light.state}:{light.confidence:.2f} "
        f"crosswalk={crosswalk.stripe_count} {text}"
    )
    cv2.putText(out, overlay[:110], (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (0, 0, 0), 3)
    cv2.putText(out, overlay[:110], (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (255, 255, 255), 1)
    return out
