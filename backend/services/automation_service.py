
from uuid import UUID
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from backend.database.models.automation import Automation
from backend.database.repositories.automation_repository import AutomationRepository


class AutomationService:
    def __init__(
        self,
        db: Session,
        automation_repository: AutomationRepository
    ):
        self.db = db
        self.automation_repository = automation_repository

    def create_automation(
            self,
            user_id: UUID,
            automation_data: dict
    ) -> Automation:

        automation_data = automation_data.copy()

        allowed_fields = {
            "title",
            "description",
            "action_type",
            "action_data",
            "schedule_type",
            "scheduled_at",
            "recurrence_interval"
        }

        automation_data = {
            key: value
            for key, value in automation_data.items()
            if key in allowed_fields
        }

        schedule_type = automation_data.get("schedule_type")

        allowed_schedule_types = ["once", "daily", "weekly", "monthly"]

        if schedule_type not in allowed_schedule_types:
            raise ValueError("Invalid schedule type")

        scheduled_at = automation_data.get("scheduled_at")

        if scheduled_at is None:
            raise ValueError("Scheduled time is required")

        if scheduled_at.utcoffset() is None:
            raise ValueError("Scheduled time must include timezone")

        if scheduled_at <= datetime.now(timezone.utc):
            raise ValueError("Scheduled time must be in the future")

        recurrence_interval = automation_data.get("recurrence_interval", 1)

        if recurrence_interval < 1:
            raise ValueError("Recurrence interval must be at least 1")

        automation_data["next_run_at"] = scheduled_at

        try:
            automation = self.automation_repository.create(
                user_id=user_id,
                automation_data=automation_data
            )

            self.db.commit()
            self.db.refresh(automation)

            return automation

        except Exception:
            self.db.rollback()
            raise

    def get_automation(
        self,
        automation_id: UUID,
        user_id: UUID
    ) -> Automation | None:

        return self.automation_repository.get_by_id(
            automation_id=automation_id,
            user_id=user_id
        )

    def get_all_automations(
        self,
        user_id: UUID
    ) -> list[Automation]:

        return self.automation_repository.get_all_by_user(
            user_id=user_id
        )

    def get_active_automations(
        self,
        user_id: UUID
    ) -> list[Automation]:

        return self.automation_repository.get_active(
            user_id=user_id
        )

    def update_automation(
        self,
        automation_id: UUID,
        user_id: UUID,
        update_data: dict
    ) -> Automation | None:

        automation = self.automation_repository.get_by_id(
            automation_id=automation_id,
            user_id=user_id
        )

        if automation is None:
            return None

        allowed_fields = {
            "title",
            "description",
            "action_type",
            "action_data",
            "schedule_type",
            "scheduled_at",
            "recurrence_interval"
        }

        update_data = {
            key: value
            for key, value in update_data.items()
            if key in allowed_fields
        }

        if "schedule_type" in update_data:
            allowed_schedule_types = ["once", "daily", "weekly", "monthly"]

            if update_data["schedule_type"] not in allowed_schedule_types:
                raise ValueError("Invalid schedule type")

        if "scheduled_at" in update_data:
            scheduled_at = update_data["scheduled_at"]

            if scheduled_at.tzinfo is None:
                raise ValueError("Scheduled time must include timezone")

            if scheduled_at <= datetime.now(timezone.utc):
                raise ValueError("Scheduled time must be in the future")

            update_data["next_run_at"] = scheduled_at

        if "recurrence_interval" in update_data:
            if update_data["recurrence_interval"] < 1:
                raise ValueError("Recurrence interval must be at least 1")

        try:
            updated_automation = self.automation_repository.update(
                automation=automation,
                update_data=update_data
            )

            self.db.commit()
            self.db.refresh(updated_automation)

            return updated_automation

        except Exception:
            self.db.rollback()
            raise

    def activate_automation(
        self,
        automation_id: UUID,
        user_id: UUID
    ) -> Automation | None:

        automation = self.automation_repository.get_by_id(
            automation_id=automation_id,
            user_id=user_id
        )

        if automation is None:
            return None

        if automation.next_run_at is None:
            raise ValueError("Automation has no scheduled execution time")

        try:
            automation = self.automation_repository.update(
                automation=automation,
                update_data={"is_active": True}
            )

            self.db.commit()
            self.db.refresh(automation)

            return automation

        except Exception:
            self.db.rollback()
            raise

    def deactivate_automation(
        self,
        automation_id: UUID,
        user_id: UUID
    ) -> Automation | None:

        automation = self.automation_repository.get_by_id(
            automation_id=automation_id,
            user_id=user_id
        )

        if automation is None:
            return None

        try:
            automation = self.automation_repository.update(
                automation=automation,
                update_data={"is_active": False}
            )

            self.db.commit()
            self.db.refresh(automation)

            return automation

        except Exception:
            self.db.rollback()
            raise

    def delete_automation(
        self,
        automation_id: UUID,
        user_id: UUID
    ) -> bool:

        try:
            deleted = self.automation_repository.delete(
                automation_id=automation_id,
                user_id=user_id
            )

            if not deleted:
                return False

            self.db.commit()
            return True

        except Exception:
            self.db.rollback()
            raise
