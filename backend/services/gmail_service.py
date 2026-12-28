
from datetime import datetime, timezone
from uuid import UUID
from typing import Any

from backend.services.integration_connection_service import (
    IntegrationConnectionService
)

from backend.integrations.integration_service_factory import (
    IntegrationServiceFactory
)


class GmailService:

    READ_SCOPES = {
        "https://www.googleapis.com/auth/gmail.readonly",
        "https://www.googleapis.com/auth/gmail.modify",
        "https://mail.google.com/"
    }

    SEND_SCOPES = {
        "https://www.googleapis.com/auth/gmail.send",
        "https://mail.google.com/"
    }

    MODIFY_SCOPES = {
        "https://www.googleapis.com/auth/gmail.modify",
        "https://mail.google.com/"
    }

    def __init__(
        self,
        integration_connection_service: IntegrationConnectionService
    ):

        self.integration_connection_service = (
            integration_connection_service
        )

        self.integration_factory = IntegrationServiceFactory()

    def _get_credentials(
        self,
        user_id: UUID
    ) -> dict:

        credentials = (
            self.integration_connection_service
            .get_connection_credentials(
                user_id=user_id,
                platform="gmail"
            )
        )

        if credentials is None:
            raise ValueError(
                "Gmail akkaunti ulanmagan. "
                "Avval Gmail hisobingizni ulang."
            )

        access_token = credentials.get("access_token")

        if not access_token:
            raise ValueError(
                "Gmail access token mavjud emas."
            )

        expires_at = credentials.get("expires_at")

        if expires_at is not None:

            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(
                    tzinfo=timezone.utc
                )

            if expires_at <= datetime.now(timezone.utc):
                raise ValueError(
                    "Gmail access token muddati tugagan. "
                    "Tokenni yangilash yoki Gmailni qayta ulash kerak."
                )

        return credentials

    def _check_scopes(
        self,
        credentials: dict,
        required_scope_groups: tuple[set[str], ...]
    ) -> None:

        granted_scopes = set(
            credentials.get("scopes") or []
        )

        for allowed_scopes in required_scope_groups:

            if not granted_scopes.intersection(allowed_scopes):
                raise PermissionError(
                    "Gmail hisobida ushbu amal uchun "
                    "kerakli ruxsat mavjud emas."
                )

    async def _execute(
        self,
        user_id: UUID,
        action: str,
        required_scope_groups: tuple[set[str], ...],
        **parameters: Any
    ) -> dict:

        credentials = self._get_credentials(
            user_id=user_id
        )

        self._check_scopes(
            credentials=credentials,
            required_scope_groups=required_scope_groups
        )

        gmail_service = self.integration_factory.create(
            platform="gmail",
            credentials=credentials
        )

        try:

            method = getattr(
                gmail_service,
                action
            )

            result = await method(**parameters)

            return result

        finally:

            await gmail_service.close()

    async def get_profile(
        self,
        user_id: UUID
    ) -> dict:

        return await self._execute(
            user_id=user_id,
            action="get_profile",
            required_scope_groups=(
                self.READ_SCOPES,
            )
        )

    async def get_messages(
        self,
        user_id: UUID,
        max_results: int = 20,
        page_token: str | None = None,
        label_ids: list[str] | None = None
    ) -> dict:

        return await self._execute(
            user_id=user_id,
            action="get_messages",
            required_scope_groups=(
                self.READ_SCOPES,
            ),
            max_results=max_results,
            page_token=page_token,
            label_ids=label_ids
        )

    async def get_message(
        self,
        user_id: UUID,
        message_id: str,
        format: str = "full"
    ) -> dict:

        return await self._execute(
            user_id=user_id,
            action="get_message",
            required_scope_groups=(
                self.READ_SCOPES,
            ),
            message_id=message_id,
            format=format
        )

    async def search_messages(
        self,
        user_id: UUID,
        query: str,
        max_results: int = 20,
        page_token: str | None = None
    ) -> dict:

        return await self._execute(
            user_id=user_id,
            action="search_messages",
            required_scope_groups=(
                self.READ_SCOPES,
            ),
            query=query,
            max_results=max_results,
            page_token=page_token
        )

    async def send_message(
        self,
        user_id: UUID,
        to: str,
        subject: str,
        body: str,
        cc: str | None = None,
        bcc: str | None = None
    ) -> dict:

        return await self._execute(
            user_id=user_id,
            action="send_message",
            required_scope_groups=(
                self.SEND_SCOPES,
            ),
            to=to,
            subject=subject,
            body=body,
            cc=cc,
            bcc=bcc
        )

    async def reply_message(
        self,
        user_id: UUID,
        message_id: str,
        body: str
    ) -> dict:

        return await self._execute(
            user_id=user_id,
            action="reply_message",
            required_scope_groups=(
                self.READ_SCOPES,
                self.SEND_SCOPES
            ),
            message_id=message_id,
            body=body
        )

    async def delete_message(
        self,
        user_id: UUID,
        message_id: str
    ) -> dict:

        return await self._execute(
            user_id=user_id,
            action="delete_message",
            required_scope_groups=(
                self.MODIFY_SCOPES,
            ),
            message_id=message_id
        )

    async def modify_message(
        self,
        user_id: UUID,
        message_id: str,
        add_labels: list[str] | None = None,
        remove_labels: list[str] | None = None
    ) -> dict:

        return await self._execute(
            user_id=user_id,
            action="modify_message",
            required_scope_groups=(
                self.MODIFY_SCOPES,
            ),
            message_id=message_id,
            add_labels=add_labels,
            remove_labels=remove_labels
        )
