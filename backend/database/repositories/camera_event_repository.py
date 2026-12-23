
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models.camera_event import CameraEvent


class CameraEventRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        user_id: UUID,
        event_data: dict
    ) -> CameraEvent:

        event = CameraEvent(
            user_id=user_id,
            **event_data
        )

        self.db.add(event)
        self.db.flush()

        return event

    def get_by_id(
        self,
        event_id: UUID,
        user_id: UUID
    ) -> CameraEvent | None:

        statement = select(CameraEvent).where(
            CameraEvent.id == event_id,
            CameraEvent.user_id == user_id
        )

        result = self.db.execute(statement)

        return result.scalar_one_or_none()

    def get_all_by_user(
        self,
        user_id: UUID
    ) -> list[CameraEvent]:

        statement = (
            select(CameraEvent)
            .where(CameraEvent.user_id == user_id)
            .order_by(CameraEvent.detected_at.desc())
        )

        result = self.db.execute(statement)

        return list(result.scalars().all())

    def get_all_by_camera(
        self,
        camera_id: UUID,
        user_id: UUID
    ) -> list[CameraEvent]:

        statement = (
            select(CameraEvent)
            .where(
                CameraEvent.camera_id == camera_id,
                CameraEvent.user_id == user_id
            )
            .order_by(CameraEvent.detected_at.desc())
        )

        result = self.db.execute(statement)

        return list(result.scalars().all())

    def delete(
        self,
        event_id: UUID,
        user_id: UUID
    ) -> bool:

        event = self.get_by_id(
            event_id=event_id,
            user_id=user_id
        )

        if event is None:
            return False

        self.db.delete(event)
        self.db.flush()

        return True
