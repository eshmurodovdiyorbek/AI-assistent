from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models.integration_connection import (
    IntegrationConnection
)


class IntegrationConnectionRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        user_id: UUID,
        connection_data: dict
    ) -> IntegrationConnection:

        connection = IntegrationConnection(
            user_id=user_id,
            **connection_data
        )

        self.db.add(connection)
        self.db.flush()

        return connection

    def get_by_id(
        self,
        connection_id: UUID,
        user_id: UUID
    ) -> IntegrationConnection | None:

        statement = select(IntegrationConnection).where(
            IntegrationConnection.id == connection_id,
            IntegrationConnection.user_id == user_id
        )

        result = self.db.execute(statement)

        return result.scalar_one_or_none()

    def get_by_user_and_platform(
        self,
        user_id: UUID,
        platform: str
    ) -> IntegrationConnection | None:

        statement = select(IntegrationConnection).where(
            IntegrationConnection.user_id == user_id,
            IntegrationConnection.platform == platform
        )

        result = self.db.execute(statement)

        return result.scalar_one_or_none()

    def get_all_by_user(
        self,
        user_id: UUID
    ) -> list[IntegrationConnection]:

        statement = (
            select(IntegrationConnection)
            .where(
                IntegrationConnection.user_id == user_id
            )
            .order_by(
                IntegrationConnection.created_at.desc()
            )
        )

        result = self.db.execute(statement)

        return list(result.scalars().all())

    def update(
        self,
        connection: IntegrationConnection,
        update_data: dict
    ) -> IntegrationConnection:

        allowed_fields = {
            "account_id",
            "account_name",
            "access_token_encrypted",
            "refresh_token_encrypted",
            "scopes",
            "expires_at",
            "is_connected"
        }

        for key, value in update_data.items():
            if key in allowed_fields:
                setattr(connection, key, value)

        self.db.flush()

        return connection

    def delete(
        self,
        connection_id: UUID,
        user_id: UUID
    ) -> bool:

        connection = self.get_by_id(
            connection_id=connection_id,
            user_id=user_id
        )

        if connection is None:
            return False

        self.db.delete(connection)
        self.db.flush()

        return True