from uuid import UUID
from uuid import uuid4
from backend.database.repositories.camera_repository import (
    CameraRepository
)

CameraType = str
CameraStatus = str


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
            camera_repository: CameraRepository,
            max_cameras_per_user: int = 5
    ):

        if max_cameras_per_user < 1:
            raise ValueError(
                "Kamera limiti kamida 1 bo'lishi kerak."
            )

        self.camera_repository = camera_repository
        self.max_cameras_per_user = max_cameras_per_user

    @staticmethod
    def _serialize_camera(camera) -> dict:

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

    def add_camera(
            self,
            user_id: UUID,
            name: str,
            camera_type: CameraType
    ) -> dict:

        if not name or not name.strip():
            raise ValueError(
                "Kamera nomi mavjud emas."
            )

        name = name.strip()

        if len(name) < 2 or len(name) > 120:
            raise ValueError(
                "Kamera nomi 2 dan 120 tagacha belgidan iborat bo'lishi kerak."
            )

        if camera_type not in self.ALLOWED_CAMERA_TYPES:
            raise ValueError(
                "Kamera turi noto'g'ri."
            )

        user_camera_count = len(
            self.camera_repository.get_all_by_user(
                user_id=user_id
            )
        )

        if user_camera_count >= self.max_cameras_per_user:
            raise ValueError(
                f"Bir foydalanuvchi maksimal "
                f"{self.max_cameras_per_user} ta kamera ulashi mumkin."
            )

        camera_data = {
            "name": name,
            "camera_type": camera_type,
            "stream_path": f"cameras/{user_id}/{UUID(int=0)}",
            "status": "pending"
        }

        camera_id = uuid4()

        camera_data["stream_path"] = (
            f"cameras/{user_id}/{camera_id}"
        )

        from backend.database.models.camera import Camera

        camera = Camera(
            id=camera_id,
            user_id=user_id,
            **camera_data
        )

        self.camera_repository.db.add(camera)
        self.camera_repository.db.flush()

        return self._serialize_camera(camera)

    def get_user_cameras(
            self,
            user_id: UUID
    ) -> list[dict]:

        cameras = self.camera_repository.get_all_by_user(
            user_id=user_id
        )

        return [
            self._serialize_camera(camera)
            for camera in cameras
        ]

    def get_camera(
            self,
            user_id: UUID,
            camera_id: UUID
    ) -> dict:

        camera = self.camera_repository.get_by_id(
            camera_id=camera_id,
            user_id=user_id
        )

        if camera is None:
            raise ValueError(
                "Kamera topilmadi yoki sizga tegishli emas."
            )

        return self._serialize_camera(camera)

    def update_camera_status(
            self,
            user_id: UUID,
            camera_id: UUID,
            status: CameraStatus
    ) -> dict:

        if status not in self.ALLOWED_STATUSES:
            raise ValueError(
                "Kamera holati noto'g'ri."
            )

        camera = self.camera_repository.update_status(
            camera_id=camera_id,
            user_id=user_id,
            status=status
        )

        if camera is None:
            raise ValueError(
                "Kamera topilmadi yoki sizga tegishli emas."
            )

        return self._serialize_camera(camera)

    def remove_camera(
            self,
            user_id: UUID,
            camera_id: UUID
    ) -> dict:

        deleted = self.camera_repository.delete(
            camera_id=camera_id,
            user_id=user_id
        )

        if not deleted:
            raise ValueError(
                "Kamera topilmadi yoki sizga tegishli emas."
            )

        return {
            "message": "Kamera muvaffaqiyatli o'chirildi.",
            "camera_id": str(camera_id)
        }

    def count_user_cameras(
            self,
            user_id: UUID
    ) -> int:

        cameras = self.camera_repository.get_all_by_user(
            user_id=user_id
        )

        return len(cameras)
