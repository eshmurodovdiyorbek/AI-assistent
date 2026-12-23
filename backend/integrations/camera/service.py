
from uuid import UUID
from pathlib import Path

import numpy as np
from fastapi import UploadFile

from backend.integrations.camera.camera_manager import (
    CameraManager,
    CameraType
)
from backend.database.repositories.camera_event_repository import (
    CameraEventRepository
)
from backend.integrations.camera.stream_manager import StreamManager
from backend.integrations.camera.vision_analyzer import VisionAnalyzer


class CameraService:

    MAX_IMAGE_SIZE = 10 * 1024 * 1024

    ALLOWED_CONTENT_TYPES = {
        "image/jpeg",
        "image/png",
        "image/webp"
    }

    def __init__(
        self,
        camera_manager: CameraManager,
        stream_manager: StreamManager,
        vision_analyzer: VisionAnalyzer,
        camera_event_repository: CameraEventRepository
    ):

        self.camera_manager = camera_manager
        self.stream_manager = stream_manager
        self.vision_analyzer = vision_analyzer
        self.camera_event_repository = camera_event_repository

    async def add_camera(
        self,
        user_id: UUID,
        name: str,
        camera_type: CameraType
    ) -> dict:

        camera = self.camera_manager.add_camera(
            user_id=user_id,
            name=name,
            camera_type=camera_type
        )

        return camera

    async def get_user_cameras(
        self,
        user_id: UUID
    ) -> list[dict]:

        cameras = self.camera_manager.get_user_cameras(
            user_id=user_id
        )

        return cameras

    async def get_camera(
        self,
        user_id: UUID,
        camera_id: UUID
    ) -> dict:

        camera = self.camera_manager.get_camera(
            user_id=user_id,
            camera_id=camera_id
        )

        return camera

    async def remove_camera(
        self,
        user_id: UUID,
        camera_id: UUID
    ) -> dict:

        self.camera_manager.get_camera(
            user_id=user_id,
            camera_id=camera_id
        )

        try:
            stream = await self.stream_manager.get_stream(
                user_id=user_id,
                camera_id=camera_id
            )

        except ValueError:
            stream = None

        if stream and stream["status"] in {"starting", "live"}:

            await self.stream_manager.stop_stream(
                user_id=user_id,
                camera_id=camera_id
            )

        result = self.camera_manager.remove_camera(
            user_id=user_id,
            camera_id=camera_id
        )

        self.vision_analyzer.clear_camera_state(
            camera_id=camera_id
        )

        return result

    async def start_stream(
        self,
        user_id: UUID,
        camera_id: UUID
    ) -> dict:

        self.camera_manager.get_camera(
            user_id=user_id,
            camera_id=camera_id
        )

        stream = await self.stream_manager.start_stream(
            user_id=user_id,
            camera_id=camera_id
        )

        return stream

    async def stop_stream(
        self,
        user_id: UUID,
        camera_id: UUID
    ) -> dict:

        self.camera_manager.get_camera(
            user_id=user_id,
            camera_id=camera_id
        )

        stream = await self.stream_manager.stop_stream(
            user_id=user_id,
            camera_id=camera_id
        )

        return stream

    async def get_stream(
        self,
        user_id: UUID,
        camera_id: UUID
    ) -> dict:

        self.camera_manager.get_camera(
            user_id=user_id,
            camera_id=camera_id
        )

        stream = await self.stream_manager.get_stream(
            user_id=user_id,
            camera_id=camera_id
        )

        return stream

    async def analyze_frame(
            self,
            user_id: UUID,
            camera_id: UUID,
            frame: np.ndarray
    ) -> dict | None:

        self.camera_manager.get_camera(
            user_id=user_id,
            camera_id=camera_id
        )

        event = self.vision_analyzer.analyze_frame(
            user_id=user_id,
            camera_id=camera_id,
            frame=frame
        )

        if event is None:
            return None

        saved_event = self.camera_event_repository.create(
            user_id=user_id,
            event_data={
                "id": event.id,
                "camera_id": event.camera_id,
                "event_type": event.event_type,
                "description": event.description,
                "confidence": event.confidence,
                "event_metadata": event.metadata,
                "detected_at": event.detected_at
            }
        )

        return {
            "id": str(saved_event.id),
            "user_id": str(saved_event.user_id),
            "camera_id": str(saved_event.camera_id),
            "event_type": saved_event.event_type,
            "description": saved_event.description,
            "confidence": saved_event.confidence,
            "detected_at": saved_event.detected_at.isoformat(),
            "metadata": saved_event.event_metadata
        }

    async def prepare_image(
        self,
        image: UploadFile
    ) -> dict:

        if not image:
            raise ValueError(
                "Rasm fayli yuborilmadi."
            )

        if image.content_type not in self.ALLOWED_CONTENT_TYPES:
            raise ValueError(
                "Faqat JPG, PNG va WEBP rasmlar qabul qilinadi."
            )

        filename = Path(
            image.filename or "image"
        ).name

        image_bytes = await image.read(
            self.MAX_IMAGE_SIZE + 1
        )

        if not image_bytes:
            raise ValueError(
                "Rasm fayli bo'sh."
            )

        if len(image_bytes) > self.MAX_IMAGE_SIZE:
            raise ValueError(
                "Rasm hajmi 10 MB dan oshmasligi kerak."
            )

        if not self._is_valid_image(
            image_bytes,
            image.content_type
        ):
            raise ValueError(
                "Rasm fayli formati noto'g'ri yoki buzilgan."
            )

        return {
            "filename": filename,
            "content_type": image.content_type,
            "size": len(image_bytes),
            "image_bytes": image_bytes
        }

    @staticmethod
    def _is_valid_image(
        image_bytes: bytes,
        content_type: str
    ) -> bool:

        if content_type == "image/jpeg":
            return image_bytes.startswith(b"\xff\xd8\xff")

        if content_type == "image/png":
            return image_bytes.startswith(
                b"\x89PNG\r\n\x1a\n"
            )

        if content_type == "image/webp":
            return (
                image_bytes.startswith(b"RIFF")
                and image_bytes[8:12] == b"WEBP"
            )

        return False
