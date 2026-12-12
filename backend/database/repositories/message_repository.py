from uuid import UUID
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session as DBSession

from backend.database.models.message import Message
from backend.database.models.conversation import Conversation


class MessageRepository:
    def __init__(self, db: DBSession):
        self.db = db


    def create(
        self,
        conversation_id: UUID,
        user_id: UUID,
        role: str,
        content: str
    ) -> Message | None:

        conversation = self.db.execute(
            select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
        ).scalar_one_or_none()

        if conversation is None:
            return None

        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content
        )
        conversation.updated_at = datetime.now(timezone.utc)
        self.db.add(message)
        self.db.flush()

        return message


    def get_by_id(
        self,
        message_id: UUID,
        conversation_id: UUID,
        user_id: UUID
    ) -> Message | None:

        statement = (
            select(Message)
            .join(Conversation)
            .where(
                Message.id == message_id,
                Message.conversation_id == conversation_id,
                Conversation.user_id == user_id
            )
        )

        result = self.db.execute(statement)

        return result.scalar_one_or_none()


    def get_by_conversation_id(
        self,
        conversation_id: UUID,
        user_id: UUID
    ) -> list[Message]:

        statement = (
            select(Message)
            .join(Conversation)
            .where(
                Message.conversation_id == conversation_id,
                Conversation.user_id == user_id
            )
            .order_by(Message.created_at.asc())
        )

        result = self.db.execute(statement)

        return list(result.scalars().all())
