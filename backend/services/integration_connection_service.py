from uuid import UUID
from typing import Any

from sqlalchemy.orm import Session

from cryptography.fernet import Fernet, InvalidToken

from backend.config.settings import settings

from backend.database.models.integration_connection import (
    IntegrationConnection
)

from backend.database.repositories.integration_connection_repository import (
    IntegrationConnectionRepository
)


class IntegrationConnectionService:
    SUPPORTED_PLATFORMS = {
        "telegram",
        "youtube",
        "instagram",
        "linkedin",
        "github",
        "gmail",
        "google_calendar",
        "whatsapp",

    }

    def __init__(
            self,
            db: Session,
            integration_connection_repository: IntegrationConnectionRepository
    ):

        self.db = db

        self.integration_connection_repository = (
            integration_connection_repository
        )

        self.fernet = Fernet(
            settings.INTEGRATION_ENCRYPTION_KEY.encode()
        )

    def _encrypt_token(
            self,
            token: str | None
    ) -> str | None:

        if not token:
            return None

        encrypted_token = self.fernet.encrypt(
            token.encode("utf-8")
        )

        return encrypted_token.decode("utf-8")

    def _decrypt_token(
            self,
            encrypted_token: str | None
    ) -> str | None:

        if not encrypted_token:
            return None

        try:
            decrypted_token = self.fernet.decrypt(
                encrypted_token.encode("utf-8")
            )

            return decrypted_token.decode("utf-8")

        except InvalidToken:
            raise ValueError(
                "Tokenni ochib bo'lmadi. "
                "Encryption key noto'g'ri yoki token buzilgan."
            )

    def _validate_platform(
            self,
            platform: str
    ) -> None:

        if platform not in self.SUPPORTED_PLATFORMS:
            raise ValueError(
                f"Qo'llab-quvvatlanmaydigan platforma: {platform}"
            )

    def _serialize_connection(
            self,
            connection: IntegrationConnection
    ) -> dict:

        return {
            "id": connection.id,
            "platform": connection.platform,
            "account_id": connection.account_id,
            "account_name": connection.account_name,
            "scopes": connection.scopes,
            "expires_at": connection.expires_at,
            "is_connected": connection.is_connected,
            "connected_at": connection.connected_at
        }

    def connect_platform(
            self,
            user_id: UUID,
            connection_data: dict
    ) -> dict:

        connection_data = connection_data.copy()

        platform = connection_data.pop("platform", None)

        if not platform:
            raise ValueError("Platforma nomi kiritilishi kerak.")

        self._validate_platform(platform)

        allowed_fields = {
            "account_id",
            "account_name",
            "access_token",
            "refresh_token",
            "scopes",
            "expires_at",
            "is_connected"
        }

        unknown_fields = set(connection_data) - allowed_fields

        if unknown_fields:
            raise ValueError(
                f"Ruxsat etilmagan maydonlar: {unknown_fields}"
            )

        normalized_data = {}

        for key, value in connection_data.items():

            if key == "access_token":
                normalized_data["access_token_encrypted"] = (
                    self._encrypt_token(value)
                )

            elif key == "refresh_token":
                normalized_data["refresh_token_encrypted"] = (
                    self._encrypt_token(value)
                )

            else:
                normalized_data[key] = value

        existing_connection = (
            self.integration_connection_repository
            .get_by_user_and_platform(
                user_id=user_id,
                platform=platform
            )
        )

        try:

            if existing_connection:

                connection = (
                    self.integration_connection_repository.update(
                        connection=existing_connection,
                        update_data=normalized_data
                    )
                )

            else:

                normalized_data["platform"] = platform

                connection = (
                    self.integration_connection_repository.create(
                        user_id=user_id,
                        connection_data=normalized_data
                    )
                )

            self.db.commit()
            self.db.refresh(connection)

            return self._serialize_connection(connection)

        except Exception:
            self.db.rollback()
            raise

    def get_connection(
            self,
            user_id: UUID,
            platform: str
    ) -> dict | None:

        self._validate_platform(platform)

        connection = (
            self.integration_connection_repository
            .get_by_user_and_platform(
                user_id=user_id,
                platform=platform
            )
        )

        if connection is None:
            return None

        return self._serialize_connection(connection)

    def get_connection_credentials(
            self,
            user_id: UUID,
            platform: str
    ) -> dict | None:

        self._validate_platform(platform)

        connection = (
            self.integration_connection_repository
            .get_by_user_and_platform(
                user_id=user_id,
                platform=platform
            )
        )

        if connection is None or not connection.is_connected:
            return None

        return {
            "platform": connection.platform,
            "account_id": connection.account_id,
            "account_name": connection.account_name,
            "access_token": self._decrypt_token(
                connection.access_token_encrypted
            ),
            "refresh_token": self._decrypt_token(
                connection.refresh_token_encrypted
            ),
            "scopes": connection.scopes,
            "expires_at": connection.expires_at
        }

    def get_all_connections(
            self,
            user_id: UUID
    ) -> list[dict]:

        connections = (
            self.integration_connection_repository.get_all_by_user(
                user_id=user_id
            )
        )

        return [
            self._serialize_connection(connection)
            for connection in connections
        ]

    def update_connection(
            self,
            user_id: UUID,
            platform: str,
            update_data: dict
    ) -> dict | None:

        self._validate_platform(platform)

        connection = (
            self.integration_connection_repository
            .get_by_user_and_platform(
                user_id=user_id,
                platform=platform
            )
        )

        if connection is None:
            return None

        allowed_fields = {
            "account_id",
            "account_name",
            "access_token",
            "refresh_token",
            "scopes",
            "expires_at",
            "is_connected"
        }

        unknown_fields = set(update_data) - allowed_fields

        if unknown_fields:
            raise ValueError(
                f"Ruxsat etilmagan maydonlar: {unknown_fields}"
            )

        normalized_data = {}

        for key, value in update_data.items():

            if key == "access_token":
                normalized_data["access_token_encrypted"] = (
                    self._encrypt_token(value)
                )

            elif key == "refresh_token":
                normalized_data["refresh_token_encrypted"] = (
                    self._encrypt_token(value)
                )

            else:
                normalized_data[key] = value

        try:

            updated_connection = (
                self.integration_connection_repository.update(
                    connection=connection,
                    update_data=normalized_data
                )
            )

            self.db.commit()
            self.db.refresh(updated_connection)

            return self._serialize_connection(updated_connection)

        except Exception:
            self.db.rollback()
            raise

    def disconnect_platform(
            self,
            user_id: UUID,
            platform: str
    ) -> bool:

        self._validate_platform(platform)

        connection = (
            self.integration_connection_repository
            .get_by_user_and_platform(
                user_id=user_id,
                platform=platform
            )
        )

        if connection is None:
            return False

        try:

            self.integration_connection_repository.update(
                connection=connection,
                update_data={
                    "is_connected": False,
                    "access_token_encrypted": None,
                    "refresh_token_encrypted": None
                }
            )

            self.db.commit()

            return True

        except Exception:
            self.db.rollback()
            raise