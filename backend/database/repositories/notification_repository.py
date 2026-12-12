from uuid import UUID
from datetime import datetime, timezone
from sqlalchemy import  select
from sqlalchemy.orm import Session

from backend.database.models.notification import Notification

class NotificationRepository():
    def __init__(self,db:Session):
        self.db = db

    def create(self,user_id: UUID , notification_data: dict) -> Notification:
        notification = Notification(
            user_id = user_id,
            **notification_data
        )

        self.db.add(notification)
        self.db.flush()
        return notification

    def get_by_id(self, notification_id: UUID, user_id: UUID) -> Notification | None:
        statement = select(Notification).where(
            Notification.id == notification_id,
            Notification.user_id == user_id
        )
        result = self.db.execute(statement)

        return result.scalar_one_or_none()

    def get_all_by_user(self, user_id: UUID) -> list[Notification]:
        statement = (select(Notification)
                     .where(Notification.user_id == user_id)
                     .order_by(Notification.created_at.desc())
                     )
        result = self.db.execute(statement)

        return list(result.scalars().all())

    def get_unread(self,user_id:UUID) -> list[Notification]:
        statement = (select(Notification)
                     .where(
            Notification.user_id == user_id,
                        Notification.is_read.is_(False))
                     .order_by(Notification.created_at.desc())
                     )
        result = self.db.execute(statement)

        return list(result.scalars().all())

    def mark_as_read(self,user_id:UUID,notification_id:UUID) -> Notification | None:
        notification = self.get_by_id(notification_id,user_id)

        if notification is None:
            return None

        notification.is_read = True
        notification.read_at = datetime.now(timezone.utc)
        self.db.flush()
        return notification

    def delete(self,notification_id:UUID,user_id:UUID) -> bool:
        notification = self.get_by_id(notification_id,user_id)
        if notification is None:
            return False
        self.db.delete(notification)
        self.db.flush()
        return True