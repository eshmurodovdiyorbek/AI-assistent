
from uuid import UUID

from sqlalchemy.orm import Session

from backend.database.repositories.message_repository import MessageRepository


class MessageService:
    def __init__(
        self,
        db: Session,
        message_repository: MessageRepository
    ):
        self.db = db
        self.message_repository = message_repository

    def create_message(
        self,
        conversation_id: UUID,
        user_id: UUID,
        role: str,
        content: str
    ):
        message = self.message_repository.create(
            conversation_id=conversation_id,
            user_id=user_id,
            role=role,
            content=content
        )

        if message is None:
            raise ValueError("Conversation not found")

        self.db.commit()
        self.db.refresh(message)

        return message

    def get_message(
        self,
        message_id: UUID,
        conversation_id: UUID,
        user_id: UUID
    ):
        message = self.message_repository.get_by_id(
            message_id=message_id,
            conversation_id=conversation_id,
            user_id=user_id
        )

        if message is None:
            raise ValueError("Message not found")

        return message

    def get_messages_by_conversation(
        self,
        conversation_id: UUID,
        user_id: UUID
    ):
        return self.message_repository.get_by_conversation_id(
            conversation_id=conversation_id,
            user_id=user_id
        )
