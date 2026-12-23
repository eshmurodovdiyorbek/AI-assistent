
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models.camera import Camera


class CameraRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        user_id: UUID,
        camera_data: dict
    ) -> Camera:

        camera = Camera(
            user_id=user_id,
            **camera_data
        )

        self.db.add(camera)
        self.db.flush()

        return camera

    def get_by_id(
        self,
        camera_id: UUID,
        user_id: UUID
    ) -> Camera | None:

        statement = select(Camera).where(
            Camera.id == camera_id,
            Camera.user_id == user_id
        )

        result = self.db.execute(statement)

        return result.scalar_one_or_none()

    def get_all_by_user(
        self,
        user_id: UUID
    ) -> list[Camera]:

        statement = (
            select(Camera)
            .where(Camera.user_id == user_id)
            .order_by(Camera.created_at.desc())
        )

        result = self.db.execute(statement)

        return list(result.scalars().all())

    def update(
        self,
        camera_id: UUID,
        user_id: UUID,
        update_data: dict
    ) -> Camera | None:

        camera = self.get_by_id(
            camera_id=camera_id,
            user_id=user_id
        )

        if camera is None:
            return None

        allowed_fields = {
            "name",
            "camera_type",
            "status"
        }

        for key, value in update_data.items():

            if key in allowed_fields:
                setattr(camera, key, value)

        self.db.flush()

        return camera

    def delete(
        self,
        camera_id: UUID,
        user_id: UUID
    ) -> bool:

        camera = self.get_by_id(
            camera_id=camera_id,
            user_id=user_id
        )

        if camera is None:
            return False

        self.db.delete(camera)
        self.db.flush()

        return True

    def update_status(
        self,
        camera_id: UUID,
        user_id: UUID,
        status: str
    ) -> Camera | None:

        camera = self.get_by_id(
            camera_id=camera_id,
            user_id=user_id
        )

        if camera is None:
            return None

        camera.status = status

        self.db.flush()

        return camera
