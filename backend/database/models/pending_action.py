
import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    Uuid,
    String,
    DateTime,
    ForeignKey,
    JSON,
    Text,
    Index,
    CheckConstraint,
    func
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.database.connection import Base


class PendingAction(Base):

    __tablename__ = "pending_actions"

    __table_args__ = (
        Index(
            "ix_pending_actions_user_conversation_status",
            "user_id",
            "conversation_id",
            "status"
        ),
        CheckConstraint(
            "status IN ('pending', 'confirmed', 'rejected', "
            "'expired', 'executing', 'executed', 'failed')",
            name="ck_pending_actions_status"
        )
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

    conversation_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    platform: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    action: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    payload: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="pending",
        server_default="pending"
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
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

    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    executed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    failure_reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )
