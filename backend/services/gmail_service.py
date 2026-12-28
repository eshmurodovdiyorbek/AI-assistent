from datetime import datetime, timezone,timedelta
from uuid import UUID
from typing import Any
import httpx
from backend.config.settings import settings

from backend.services.integration_connection_service import (
    IntegrationConnectionService
)

from backend.integrations.integration_service_factory import (
    IntegrationServiceFactory
)


class GmailService:

    GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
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

    async def _refresh_access_token(
        self,
        user_id: UUID,
        credentials: dict
    ) -> dict:

        refresh_token = credentials.get("refresh_token")

        if not refresh_token:
            raise ValueError(
                "Gmail Refresh Token mavjud emas. "
                "Gmail akkauntini qayta ulash kerak."
            )

        if (
            not settings.GOOGLE_CLIENT_ID
            or not settings.GOOGLE_CLIENT_SECRET
        ):
            raise ValueError(
                "Google OAuth sozlamalari mavjud emas."
            )

        token_request_data = {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token"
        }

        try:

            async with httpx.AsyncClient(timeout=20.0) as client:

                response = await client.post(
                    self.GOOGLE_TOKEN_URL,
                    data=token_request_data
                )

        except httpx.RequestError as error:

            raise RuntimeError(
                "Google token serveriga ulanishda xatolik."
            ) from error

        if response.status_code != 200:

            try:
                error_data = response.json()
            except ValueError:
                error_data = {}

            if error_data.get("error") == "invalid_grant":
                raise ValueError(
                    "Gmail Refresh Token yaroqsiz yoki bekor qilingan. "
                    "Gmail akkauntini qayta ulash kerak."
                )

            raise RuntimeError(
                "Google Access Token'ni yangilay olmadi."
            )

        token_data = response.json()

        new_access_token = token_data.get("access_token")

        if not new_access_token:
            raise RuntimeError(
                "Google yangi Access Token qaytarmadi."
            )

        expires_in = int(
            token_data.get("expires_in", 3600)
        )

        if expires_in <= 0:
            raise RuntimeError(
                "Google qaytargan token muddati noto'g'ri."
            )

        expires_at = (
            datetime.now(timezone.utc)
            + timedelta(seconds=expires_in)
        )

        update_data = {
            "access_token": new_access_token,
            "expires_at": expires_at
        }

        new_refresh_token = token_data.get("refresh_token")

        if new_refresh_token:
            update_data["refresh_token"] = new_refresh_token

        updated_connection = (
            self.integration_connection_service.update_connection(
                user_id=user_id,
                platform="gmail",
                update_data=update_data
            )
        )

        if updated_connection is None:
            raise ValueError(
                "Gmail ulanishi bazada topilmadi."
            )

        credentials["access_token"] = new_access_token
        credentials["expires_at"] = expires_at

        if new_refresh_token:
            credentials["refresh_token"] = new_refresh_token

        return credentials

    async def _get_credentials(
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

        if not credentials.get("access_token"):
            raise ValueError(
                "Gmail Access Token mavjud emas"
            )

        expires_at = credentials.get("expires_at")

        if expires_at is None:
            credentials = await self._refresh_access_token(
                user_id=user_id,
                credentials=credentials
            )
        else:
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(
                    tzinfo=timezone.utc
                )
            refresh_threshold = (
                datetime.now(timezone.utc) + timedelta(seconds=60))

            if expires_at <= refresh_threshold:
                credentials = await self._refresh_access_token(
                    user_id=user_id,
                    credentials=credentials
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

            return  await method(**parameters)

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
