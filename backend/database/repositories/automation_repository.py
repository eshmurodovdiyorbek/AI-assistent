from uuid import UUID
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models.automation import Automation

class AutomationRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, user_id: UUID, automation_data: dict) -> Automation:
        automation = Automation(
            user_id=user_id,
            **automation_data
        )

        self.db.add(automation)
        self.db.flush()

        return automation

    def get_by_id(
        self,
        automation_id: UUID,
        user_id: UUID
    ) -> Automation | None:
        result = self.db.execute(
            select(Automation).where(
                Automation.id == automation_id,
                Automation.user_id == user_id
            )
        )

        return result.scalar_one_or_none()

    def get_all_by_user(self, user_id: UUID) -> list[Automation]:
        result = self.db.execute(
            select(Automation)
            .where(Automation.user_id == user_id)
            .order_by(Automation.created_at.desc())
        )

        return list(result.scalars().all())

    def get_active(self, user_id: UUID) -> list[Automation]:
        result = self.db.execute(
            select(Automation)
            .where(
                Automation.user_id == user_id,
                Automation.is_active.is_(True)
            )
            .order_by(Automation.next_run_at.asc())
        )

        return list(result.scalars().all())

    def get_due_automations(self, current_time: datetime) -> list[Automation]:
        result = self.db.execute(
            select(Automation)
            .where(
                Automation.is_active.is_(True),
                Automation.next_run_at <= current_time,
                Automation.next_run_at.is_not(None)
            )
            .order_by(Automation.next_run_at.asc())
        )

        return list(result.scalars().all())

    def update(
        self,
        automation: Automation,
        update_data: dict
    ) -> Automation:
        for key, value in update_data.items():
            setattr(automation, key, value)

        self.db.flush()

        return automation

    def delete(
        self,
        automation_id: UUID,
        user_id: UUID
    ) -> bool:
        automation = self.get_by_id(
            automation_id=automation_id,
            user_id=user_id
        )

        if automation is None:
            return False

        self.db.delete(automation)
        self.db.flush()

        return True
