
from uuid import UUID
from sqlalchemy.orm import Session

from backend.database.repositories.notification_repository import NotificationRepository


class NotificationService:
    def __init__(
        self,
        db: Session,
        notification_repository: NotificationRepository
    ):
        self.db = db
        self.notification_repository = notification_repository

    def create_notification(
        self,
        user_id: UUID,
        notification_data: dict
    ):
        notification = self.notification_repository.create(
            user_id=user_id,
            notification_data=notification_data
        )

        self.db.commit()
        self.db.refresh(notification)

        return notification

    def get_notification(
        self,
        notification_id: UUID,
        user_id: UUID
    ):
        notification = self.notification_repository.get_by_id(
            notification_id=notification_id,
            user_id=user_id
        )

        if notification is None:
            raise ValueError("Notification not found")

        return notification

    def get_all_notifications(self, user_id: UUID):
        return self.notification_repository.get_all_by_user(
            user_id=user_id
        )

    def get_unread_notifications(self, user_id: UUID):
        return self.notification_repository.get_unread(
            user_id=user_id
        )

    def get_unread_count(self, user_id: UUID) -> int:
        notifications = self.notification_repository.get_unread(
            user_id=user_id
        )

        return len(notifications)

    def mark_as_read(
        self,
        notification_id: UUID,
        user_id: UUID
    ):
        notification = self.notification_repository.mark_as_read(
            user_id=user_id,
            notification_id=notification_id
        )

        if notification is None:
            raise ValueError("Notification not found")

        self.db.commit()
        self.db.refresh(notification)

        return notification

    def mark_all_as_read(self, user_id: UUID) -> int:
        notifications = self.notification_repository.get_unread(
            user_id=user_id
        )

        for notification in notifications:
            self.notification_repository.mark_as_read(
                user_id=user_id,
                notification_id=notification.id
            )

        self.db.commit()

        return len(notifications)

    def delete_notification(
        self,
        notification_id: UUID,
        user_id: UUID
    ) -> bool:
        deleted = self.notification_repository.delete(
            notification_id=notification_id,
            user_id=user_id
        )

        if not deleted:
            return False

        self.db.commit()

        return True
