
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session as DBSession

from backend.database.models.chat_message import ChatMessage


class ChatMessageRepository:

    def __init__(self, db: DBSession):
        self.db = db

    def create(
        self,
        conversation_id: UUID,
        role: str,
        content: str
    ) -> ChatMessage:

        message = ChatMessage(
            conversation_id=conversation_id,
            role=role,
            content=content
        )

        self.db.add(message)
        self.db.flush()

        return message

    def get_by_conversation_id(
        self,
        conversation_id: UUID
    ) -> list[ChatMessage]:

        statement = (
            select(ChatMessage)
            .where(
                ChatMessage.conversation_id == conversation_id
            )
            .order_by(ChatMessage.created_at.asc())
        )

        result = self.db.execute(statement)

        return list(result.scalars().all())

    def get_recent_messages(
        self,
        conversation_id: UUID,
        limit: int = 20
    ) -> list[ChatMessage]:

        statement = (
            select(ChatMessage)
            .where(
                ChatMessage.conversation_id == conversation_id
            )
            .order_by(ChatMessage.created_at.desc())
            .limit(limit)
        )

        result = self.db.execute(statement)

        messages = list(result.scalars().all())

        return list(reversed(messages))
