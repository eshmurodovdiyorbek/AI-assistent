import uuid

from datetime import datetime

from sqlalchemy import (
    Uuid,
    String,
    Text,
    DateTime,
    ForeignKey,
    Boolean,
    JSON,
    UniqueConstraint,
    func
)

from sqlalchemy.orm import Mapped, mapped_column

from backend.database.connection import Base


class IntegrationConnection(Base):

    __tablename__ = "integration_connections"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "platform",
            name="uq_integration_connections_user_platform"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    platform: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    account_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    account_name: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    access_token_encrypted: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    refresh_token_encrypted: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    scopes: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False,
        default=list
    )

    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    is_connected: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True
    )

    connected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )