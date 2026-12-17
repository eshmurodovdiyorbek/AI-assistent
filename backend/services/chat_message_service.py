
from uuid import UUID

from sqlalchemy.orm import Session

from backend.database.models.chat_message import ChatMessage
from backend.database.repositories.chat_message_repository import (
    ChatMessageRepository
)


class ChatMessageService:

    def __init__(
        self,
        db: Session,
        chat_message_repository: ChatMessageRepository
    ):
        self.db = db
        self.chat_message_repository = chat_message_repository

    def create_message(
        self,
        conversation_id: UUID,
        role: str,
        content: str
    ) -> ChatMessage:

        message = self.chat_message_repository.create(
            conversation_id=conversation_id,
            role=role,
            content=content
        )

        self.db.commit()
        self.db.refresh(message)

        return message

    def get_all_messages(
        self,
        conversation_id: UUID
    ) -> list[ChatMessage]:

        return self.chat_message_repository.get_by_conversation_id(
            conversation_id=conversation_id
        )

    def get_recent_messages(
        self,
        conversation_id: UUID,
        limit: int = 20
    ) -> list[ChatMessage]:

        return self.chat_message_repository.get_recent_messages(
            conversation_id=conversation_id,
            limit=limit
        )
