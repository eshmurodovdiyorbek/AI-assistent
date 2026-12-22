
import asyncio

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4


CameraType = Literal["usb", "phone", "ip"]

CameraStatus = Literal[
    "pending",
    "connected",
    "disconnected",
    "error"
]


@dataclass
class CameraRecord:

    id: UUID
    user_id: UUID
    name: str
    camera_type: CameraType
    stream_path: str
    status: CameraStatus
    created_at: datetime
    updated_at: datetime


class CameraManager:

    ALLOWED_CAMERA_TYPES = {
        "usb",
        "phone",
        "ip"
    }

    ALLOWED_STATUSES = {
        "pending",
        "connected",
        "disconnected",
        "error"
    }

    def __init__(
        self,
        max_cameras_per_user: int = 5
    ):

        if max_cameras_per_user < 1:
            raise ValueError(
                "Kamera limiti kamida 1 bo'lishi kerak."
            )

        self.max_cameras_per_user = max_cameras_per_user

        self._cameras: dict[UUID, CameraRecord] = {}

        self._lock = asyncio.Lock()

    @staticmethod
    def _serialize_camera(camera: CameraRecord) -> dict:

        return {
            "id": str(camera.id),
            "user_id": str(camera.user_id),
            "name": camera.name,
            "camera_type": camera.camera_type,
            "stream_path": camera.stream_path,
            "status": camera.status,
            "created_at": camera.created_at.isoformat(),
            "updated_at": camera.updated_at.isoformat()
        }

    async def add_camera(
        self,
        user_id: UUID,
        name: str,
        camera_type: CameraType
    ) -> dict:

        if not name or not name.strip():
            raise ValueError(
                "Kamera nomi mavjud emas."
            )

        if camera_type not in self.ALLOWED_CAMERA_TYPES:
            raise ValueError(
                "Kamera turi noto'g'ri."
            )

        async with self._lock:

            user_camera_count = sum(
                1
                for camera in self._cameras.values()
                if camera.user_id == user_id
            )

            if user_camera_count >= self.max_cameras_per_user:
                raise ValueError(
                    f"Bir foydalanuvchi maksimal "
                    f"{self.max_cameras_per_user} ta kamera ulashi mumkin."
                )

            camera_id = uuid4()

            now = datetime.now(timezone.utc)

            camera = CameraRecord(
                id=camera_id,
                user_id=user_id,
                name=name.strip(),
                camera_type=camera_type,
                stream_path=(
                    f"cameras/{user_id}/{camera_id}"
                ),
                status="pending",
                created_at=now,
                updated_at=now
            )

            self._cameras[camera_id] = camera

            return self._serialize_camera(camera)

    async def get_user_cameras(
        self,
        user_id: UUID
    ) -> list[dict]:

        async with self._lock:

            return [
                self._serialize_camera(camera)
                for camera in self._cameras.values()
                if camera.user_id == user_id
            ]

    async def get_camera(
        self,
        user_id: UUID,
        camera_id: UUID
    ) -> dict:

        async with self._lock:

            camera = self._cameras.get(camera_id)

            if camera is None or camera.user_id != user_id:
                raise ValueError(
                    "Kamera topilmadi yoki sizga tegishli emas."
                )

            return self._serialize_camera(camera)

    async def update_camera_status(
        self,
        user_id: UUID,
        camera_id: UUID,
        status: CameraStatus
    ) -> dict:

        if status not in self.ALLOWED_STATUSES:
            raise ValueError(
                "Kamera holati noto'g'ri."
            )

        async with self._lock:

            camera = self._cameras.get(camera_id)

            if camera is None or camera.user_id != user_id:
                raise ValueError(
                    "Kamera topilmadi yoki sizga tegishli emas."
                )

            camera.status = status

            camera.updated_at = datetime.now(timezone.utc)

            return self._serialize_camera(camera)

    async def remove_camera(
        self,
        user_id: UUID,
        camera_id: UUID
    ) -> dict:

        async with self._lock:

            camera = self._cameras.get(camera_id)

            if camera is None or camera.user_id != user_id:
                raise ValueError(
                    "Kamera topilmadi yoki sizga tegishli emas."
                )

            del self._cameras[camera_id]

            return {
                "message": "Kamera ro'yxatdan olib tashlandi.",
                "camera_id": str(camera_id)
            }

    async def count_user_cameras(
        self,
        user_id: UUID
    ) -> int:

        async with self._lock:

            return sum(
                1
                for camera in self._cameras.values()
                if camera.user_id == user_id
            )
