
from uuid import UUID

from sqlalchemy.orm import Session

from backend.database.repositories.conversation_repository import ConversationRepository


class ConversationService:
    def __init__(
        self,
        db: Session,
        conversation_repository: ConversationRepository
    ):
        self.db = db
        self.conversation_repository = conversation_repository

    # 1. Yangi suhbat yaratish
    def create_conversation(
        self,
        user_id: UUID,
        title: str = "Yangi suhbat"
    ):
        conversation = self.conversation_repository.create(
            user_id=user_id,
            title=title
        )

        self.db.commit()
        self.db.refresh(conversation)

        return conversation

    def get_conversation(
        self,
        conversation_id: UUID,
        user_id: UUID
    ):
        conversation = self.conversation_repository.get_by_id(
            conversation_id=conversation_id,
            user_id=user_id
        )

        if conversation is None:
            raise ValueError("Conversation not found")

        return conversation

    def get_all_conversations(self, user_id: UUID):
        return self.conversation_repository.get_by_user_id(
            user_id=user_id
        )

    def update_conversation_title(
        self,
        conversation_id: UUID,
        user_id: UUID,
        new_title: str
    ):
        conversation = self.conversation_repository.update_title(
            conversation_id=conversation_id,
            user_id=user_id,
            new_title=new_title
        )

        if conversation is None:
            raise ValueError("Conversation not found")

        self.db.commit()
        self.db.refresh(conversation)

        return conversation
