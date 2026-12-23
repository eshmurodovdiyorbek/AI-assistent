from uuid import UUID
from fastapi import UploadFile
from pathlib import Path

from backend.integrations.camera.camera_manager import CameraManager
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
        vision_analyzer: VisionAnalyzer
    ):
        self.camera = camera_manager
        self.stream = stream_manager
        self.vision = vision_analyzer


    async def add_camera(self,user_id: UUID,name:str,camera_type: str) -> dict:
        camera = await self.camera_manager.add_camera(
            user_id=user_id,
            name=name,
            camera_type=camera_type
        )

        return camera

    async def get_user_camera(self,user_id: UUID) -> list[dict]:
        cameras = await self.camera_manager.get_user_cameras(user_id=user_id)
        return cameras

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
