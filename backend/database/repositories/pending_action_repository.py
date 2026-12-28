
from uuid import UUID
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models.pending_action import PendingAction


class PendingActionRepository:

    ALLOWED_STATUSES = {
        "pending",
        "confirmed",
        "rejected",
        "expired",
        "executing",
        "executed",
        "failed"
    }

    STATUS_TRANSITIONS = {
        "pending": {"confirmed", "rejected", "expired"},
        "confirmed": {"executing", "expired"},
        "executing": {"executed", "failed"},
        "rejected": set(),
        "expired": set(),
        "executed": set(),
        "failed": set()
    }

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        user_id: UUID,
        action_data: dict
    ) -> PendingAction:

        allowed_fields = {
            "conversation_id",
            "platform",
            "action",
            "payload",
            "expires_at"
        }

        unknown_fields = set(action_data) - allowed_fields

        if unknown_fields:
            raise ValueError(
                f"Ruxsat etilmagan maydonlar: {unknown_fields}"
            )

        required_fields = allowed_fields

        missing_fields = required_fields - set(action_data)

        if missing_fields:
            raise ValueError(
                f"Majburiy maydonlar mavjud emas: {missing_fields}"
            )

        pending_action = PendingAction(
            user_id=user_id,
            **action_data
        )

        self.db.add(pending_action)
        self.db.flush()

        return pending_action

    def get_by_id(
        self,
        action_id: UUID,
        user_id: UUID
    ) -> PendingAction | None:

        statement = select(PendingAction).where(
            PendingAction.id == action_id,
            PendingAction.user_id == user_id
        )

        result = self.db.execute(statement)

        return result.scalar_one_or_none()

    def get_pending_by_conversation(
        self,
        user_id: UUID,
        conversation_id: UUID
    ) -> list[PendingAction]:

        now = datetime.now(timezone.utc)

        statement = (
            select(PendingAction)
            .where(
                PendingAction.user_id == user_id,
                PendingAction.conversation_id == conversation_id,
                PendingAction.status == "pending",
                PendingAction.expires_at > now
            )
            .order_by(PendingAction.created_at.desc())
        )

        result = self.db.execute(statement)

        return list(result.scalars().all())

    def get_latest_pending_by_conversation(
        self,
        user_id: UUID,
        conversation_id: UUID
    ) -> PendingAction | None:

        now = datetime.now(timezone.utc)

        statement = (
            select(PendingAction)
            .where(
                PendingAction.user_id == user_id,
                PendingAction.conversation_id == conversation_id,
                PendingAction.status == "pending",
                PendingAction.expires_at > now
            )
            .order_by(PendingAction.created_at.desc())
            .limit(1)
        )

        result = self.db.execute(statement)

        return result.scalar_one_or_none()

    def update_status(
        self,
        action_id: UUID,
        user_id: UUID,
        new_status: str,
        expected_status: str | None = None,
        failure_reason: str | None = None
    ) -> PendingAction | None:

        if new_status not in self.ALLOWED_STATUSES:
            raise ValueError(
                "Noto'g'ri amal statusi."
            )

        statement = (
            select(PendingAction)
            .where(
                PendingAction.id == action_id,
                PendingAction.user_id == user_id
            )
            .with_for_update()
        )

        pending_action = self.db.execute(
            statement
        ).scalar_one_or_none()

        if pending_action is None:
            return None

        current_status = pending_action.status

        if expected_status is not None:
            if current_status != expected_status:
                return None

        allowed_transitions = self.STATUS_TRANSITIONS.get(
            current_status,
            set()
        )

        if new_status not in allowed_transitions:
            raise ValueError(
                f"Amal holatini {current_status} dan "
                f"{new_status} ga o'zgartirib bo'lmaydi."
            )

        now = datetime.now(timezone.utc)

        pending_action.status = new_status
        pending_action.updated_at = now

        if new_status in {
            "confirmed",
            "rejected",
            "expired"
        }:
            pending_action.resolved_at = now

        if new_status == "executed":
            pending_action.executed_at = now

        if new_status == "failed":
            pending_action.failure_reason = failure_reason

        self.db.flush()

        return pending_action

    def claim_for_execution(
        self,
        action_id: UUID,
        user_id: UUID
    ) -> PendingAction | None:

        statement = (
            select(PendingAction)
            .where(
                PendingAction.id == action_id,
                PendingAction.user_id == user_id
            )
            .with_for_update()
        )

        pending_action = self.db.execute(
            statement
        ).scalar_one_or_none()

        if pending_action is None:
            return None

        if pending_action.status != "confirmed":
            return None

        now = datetime.now(timezone.utc)

        expires_at = pending_action.expires_at

        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(
                tzinfo=timezone.utc
            )

        if expires_at <= now:

            pending_action.status = "expired"
            pending_action.resolved_at = now
            pending_action.updated_at = now

            self.db.flush()

            return None

        pending_action.status = "executing"
        pending_action.updated_at = now

        self.db.flush()

        return pending_action

    def get_all_by_user(
        self,
        user_id: UUID
    ) -> list[PendingAction]:

        statement = (
            select(PendingAction)
            .where(
                PendingAction.user_id == user_id
            )
            .order_by(
                PendingAction.created_at.desc()
            )
        )

        result = self.db.execute(statement)

        return list(result.scalars().all())
