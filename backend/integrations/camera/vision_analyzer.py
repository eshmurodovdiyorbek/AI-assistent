from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4
import cv2


@dataclass
class DetectedEvent:

    id: UUID
    user_id: UUID
    camera_id: UUID

    event_type: str
    description: str

    confidence: float | None = None

    detected_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    metadata: dict[str, Any] = field(
        default_factory=dict
    )


class VisionAnalyzer:

    def __init__(
        self,
        confidence_threshold: float = 0.70,
        frame_interval_seconds: float = 2.0, ):

        if not 0.0 <= confidence_threshold <= 1.0:
            raise ValueError(
                "Confidence threshold 0 va 1 oralig'ida bo'lishi kerak."
            )

        if frame_interval_seconds <= 0:
            raise ValueError(
                "Frame interval 0 dan katta bo'lishi kerak."
            )

        self.confidence_threshold = confidence_threshold
        self.frame_interval_seconds = frame_interval_seconds
        self._background_subtractors = {},
        self._frame_counts = {}
        self._last_analysis_times = {}


    def detect_motion(
        self,
        camera_id: UUID,
        frame: Any,
        min_motion_area: float = 500.0
    ) -> dict:

        if frame is None or not hasattr(frame, "shape"):
            raise ValueError(
                "Kameradan yaroqli video kadr kelmadi."
            )

        if min_motion_area <= 0:
            raise ValueError(
                "Harakat maydoni 0 dan katta bo'lishi kerak."
            )

        subtractor = self._background_subtractors.get(camera_id)

        if subtractor is None:

            subtractor = cv2.createBackgroundSubtractorMOG2(
                history=300,
                varThreshold=25,
                detectShadows=False
            )

            self._background_subtractors[camera_id] = subtractor
            self._frame_counts[camera_id] = 0

        blurred_frame = cv2.GaussianBlur(
            frame,
            (5, 5),
            0
        )

        mask = subtractor.apply(blurred_frame)

        _, mask = cv2.threshold(
            mask,
            200,
            255,
            cv2.THRESH_BINARY
        )

        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        motion_areas = [
            cv2.contourArea(contour)
            for contour in contours
            if cv2.contourArea(contour) >= min_motion_area
        ]

        self._frame_counts[camera_id] += 1

        if self._frame_counts[camera_id] <= 2:
            return {
                "motion_detected": False,
                "motion_area": 0.0,
                "reason": "background_learning",
                "detected_at": datetime.now(timezone.utc).isoformat()
            }

        largest_area = max(motion_areas, default=0.0)

        return {
            "motion_detected": bool(motion_areas),
            "motion_area": float(largest_area),
            "reason": (
                "motion_detected"
                if motion_areas
                else "no_motion"
            ),
            "detected_at": datetime.now(timezone.utc).isoformat()
        }


    def analyze_frame(
        self,
        user_id: UUID,
        camera_id: UUID,
        frame: Any
    ) -> DetectedEvent | None:

        now = datetime.now(timezone.utc)

        last_analysis = self._last_analysis_times.get(camera_id)

        if last_analysis is not None:

            elapsed = (now - last_analysis).total_seconds()

            if elapsed < self.frame_interval_seconds:
                return None

        self._last_analysis_times[camera_id] = now

        motion_result = self.detect_motion(
            camera_id=camera_id,
            frame=frame
        )

        if not motion_result["motion_detected"]:
            return None

        event = DetectedEvent(
            id=uuid4(),
            user_id=user_id,
            camera_id=camera_id,
            event_type="motion",
            description="Kamera harakatni aniqladi.",
            confidence=None,
            metadata={
                "motion_area": motion_result["motion_area"],
                "reason": motion_result["reason"]
            }
        )

        return event


    def clear_camera_state(
        self,
        camera_id: UUID
    ) -> None:

        self._background_subtractors.pop(
            camera_id,
            None
        )

        self._frame_counts.pop(
            camera_id,
            None
        )

        self._last_analysis_times.pop(
            camera_id,
            None
        )

