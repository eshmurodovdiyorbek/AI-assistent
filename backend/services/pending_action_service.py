
import json

from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from backend.database.models.pending_action import PendingAction

from backend.database.repositories.pending_action_repository import (
    PendingActionRepository
)


class PendingActionService:

    SUPPORTED_PLATFORMS = {
        "gmail",
        "youtube",
        "instagram",
        "linkedin",
        "telegram",
        "whatsapp",
        "github",
        "google_calendar"
    }

    FORBIDDEN_PAYLOAD_KEYS = {
        "access_token",
        "refresh_token",
        "client_secret",
        "password",
        "authorization",
        "api_key",
        "secret"
    }

    APPROVAL_EXPIRE_MINUTES = 5

    MAX_PAYLOAD_SIZE = 65536

    def __init__(
        self,
        db: Session,
        pending_action_repository: PendingActionRepository
    ):

        self.db = db

        self.pending_action_repository = (
            pending_action_repository
        )

    def _validate_action_data(
        self,
        platform: str,
        action: str,
        payload: dict
    ) -> None:

        if platform not in self.SUPPORTED_PLATFORMS:
            raise ValueError(
                f"Qo'llab-quvvatlanmaydigan platforma: {platform}"
            )

        if not action or not action.strip():
            raise ValueError(
                "Amal nomi ko'rsatilishi kerak."
            )

        if len(action) > 100:
            raise ValueError(
                "Amal nomi juda uzun."
            )

        if not isinstance(payload, dict):
            raise ValueError(
                "Payload dict formatida bo'lishi kerak."
            )

        self._check_payload_security(payload)

        try:

            serialized_payload = json.dumps(
                payload,
                ensure_ascii=False
            )

        except (TypeError, ValueError) as error:

            raise ValueError(
                "Payload JSON formatida saqlashga yaroqsiz."
            ) from error

        if len(serialized_payload.encode("utf-8")) > self.MAX_PAYLOAD_SIZE:
            raise ValueError(
                "Payload hajmi 64 KB dan oshmasligi kerak. "
                "Katta fayllarni alohida fayl saqlash tizimida saqlang."
            )

    def _check_payload_security(
        self,
        value,
        parent_key: str = ""
    ) -> None:

        if isinstance(value, dict):

            for key, nested_value in value.items():

                normalized_key = str(key).lower().strip()

                if normalized_key in self.FORBIDDEN_PAYLOAD_KEYS:
                    raise ValueError(
                        f"Payload ichida '{key}' saqlash mumkin emas."
                    )

                self._check_payload_security(
                    value=nested_value,
                    parent_key=normalized_key
                )

        elif isinstance(value, list):

            for item in value:
                self._check_payload_security(item)

    def create_pending_action(
        self,
        user_id: UUID,
        conversation_id: UUID,
        platform: str,
        action: str,
        payload: dict
    ) -> dict:

        self._validate_action_data(
            platform=platform,
            action=action,
            payload=payload
        )

        now = datetime.now(timezone.utc)

        action_data = {
            "conversation_id": conversation_id,
            "platform": platform,
            "action": action,
            "payload": payload,
            "expires_at": (
                now + timedelta(
                    minutes=self.APPROVAL_EXPIRE_MINUTES
                )
            )
        }

        try:

            pending_action = (
                self.pending_action_repository.create(
                    user_id=user_id,
                    action_data=action_data
                )
            )

            self.db.commit()
            self.db.refresh(pending_action)

            return self._serialize_action(
                pending_action
            )

        except Exception:

            self.db.rollback()
            raise

    @staticmethod
    def _serialize_action(
        pending_action: PendingAction
    ) -> dict:

        return {
            "id": pending_action.id,
            "user_id": pending_action.user_id,
            "conversation_id": pending_action.conversation_id,
            "platform": pending_action.platform,
            "action": pending_action.action,
            "payload": pending_action.payload,
            "status": pending_action.status,
            "expires_at": pending_action.expires_at,
            "created_at": pending_action.created_at,
            "resolved_at": pending_action.resolved_at,
            "executed_at": pending_action.executed_at,
            "failure_reason": pending_action.failure_reason
        }

    def get_action(
        self,
        action_id: UUID,
        user_id: UUID,
        conversation_id: UUID
    ) -> dict | None:

        pending_action = (
            self.pending_action_repository.get_by_id(
                action_id=action_id,
                user_id=user_id
            )
        )

        if pending_action is None:
            return None

        if pending_action.conversation_id != conversation_id:
            return None

        return self._serialize_action(
            pending_action
        )

    def get_pending_actions(
        self,
        user_id: UUID,
        conversation_id: UUID
    ) -> list[dict]:

        actions = (
            self.pending_action_repository
            .get_pending_by_conversation(
                user_id=user_id,
                conversation_id=conversation_id
            )
        )

        return [
            self._serialize_action(action)
            for action in actions
        ]

    def confirm_action(
        self,
        action_id: UUID,
        user_id: UUID,
        conversation_id: UUID
    ) -> dict:

        pending_action = (
            self.pending_action_repository.get_by_id(
                action_id=action_id,
                user_id=user_id
            )
        )

        if pending_action is None:
            raise ValueError(
                "Tasdiqlanadigan amal topilmadi."
            )

        if pending_action.conversation_id != conversation_id:
            raise ValueError(
                "Bu amal boshqa suhbatga tegishli."
            )

        if pending_action.status != "pending":
            raise ValueError(
                "Bu amal allaqachon hal qilingan."
            )

        try:

            now = datetime.now(timezone.utc)

            expires_at = pending_action.expires_at

            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(
                    tzinfo=timezone.utc
                )

            if expires_at <= now:

                updated_action = (
                    self.pending_action_repository.update_status(
                        action_id=action_id,
                        user_id=user_id,
                        new_status="expired",
                        expected_status="pending"
                    )
                )

                if updated_action is None:
                    raise ValueError(
                        "Amal holati o'zgargan."
                    )

                self.db.commit()

                return self._serialize_action(
                    updated_action
                )

            updated_action = (
                self.pending_action_repository.update_status(
                    action_id=action_id,
                    user_id=user_id,
                    new_status="confirmed",
                    expected_status="pending"
                )
            )

            if updated_action is None:
                raise ValueError(
                    "Amalni tasdiqlab bo'lmadi. "
                    "U allaqachon hal qilingan bo'lishi mumkin."
                )

            self.db.commit()

            return self._serialize_action(
                updated_action
            )

        except Exception:

            self.db.rollback()
            raise

    def reject_action(
        self,
        action_id: UUID,
        user_id: UUID,
        conversation_id: UUID
    ) -> dict:

        pending_action = (
            self.pending_action_repository.get_by_id(
                action_id=action_id,
                user_id=user_id
            )
        )

        if pending_action is None:
            raise ValueError(
                "Rad etiladigan amal topilmadi."
            )

        if pending_action.conversation_id != conversation_id:
            raise ValueError(
                "Bu amal boshqa suhbatga tegishli."
            )

        try:

            updated_action = (
                self.pending_action_repository.update_status(
                    action_id=action_id,
                    user_id=user_id,
                    new_status="rejected",
                    expected_status="pending"
                )
            )

            if updated_action is None:
                raise ValueError(
                    "Bu amalni rad etib bo'lmadi. "
                    "U allaqachon hal qilingan bo'lishi mumkin."
                )

            self.db.commit()

            return self._serialize_action(
                updated_action
            )

        except Exception:

            self.db.rollback()
            raise

    def claim_for_execution(
        self,
        action_id: UUID,
        user_id: UUID,
        conversation_id: UUID
    ) -> dict | None:

        pending_action = (
            self.pending_action_repository.get_by_id(
                action_id=action_id,
                user_id=user_id
            )
        )

        if pending_action is None:
            return None

        if pending_action.conversation_id != conversation_id:
            return None

        try:

            claimed_action = (
                self.pending_action_repository
                .claim_for_execution(
                    action_id=action_id,
                    user_id=user_id
                )
            )

            if claimed_action is None:
                self.db.commit()
                return None

            self.db.commit()

            return self._serialize_action(
                claimed_action
            )

        except Exception:

            self.db.rollback()
            raise

    def complete_action(
        self,
        action_id: UUID,
        user_id: UUID
    ) -> dict:

        try:

            action = (
                self.pending_action_repository.update_status(
                    action_id=action_id,
                    user_id=user_id,
                    new_status="executed",
                    expected_status="executing"
                )
            )

            if action is None:
                raise ValueError(
                    "Bajarilayotgan amal topilmadi."
                )

            self.db.commit()

            return self._serialize_action(action)

        except Exception:

            self.db.rollback()
            raise

    def fail_action(
        self,
        action_id: UUID,
        user_id: UUID,
        failure_reason: str
    ) -> dict:

        try:

            action = (
                self.pending_action_repository.update_status(
                    action_id=action_id,
                    user_id=user_id,
                    new_status="failed",
                    expected_status="executing",
                    failure_reason=failure_reason[:2000]
                )
            )

            if action is None:
                raise ValueError(
                    "Bajarilayotgan amal topilmadi."
                )

            self.db.commit()

            return self._serialize_action(action)

        except Exception:

            self.db.rollback()
            raise
