
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session as DBSession

from backend.database.models.conversation import Conversation


class ConversationRepository:
    def __init__(self, db: DBSession):
        self.db = db


    def create(
        self,
        user_id: UUID,
        title: str = "Yangi suhbat"
    ) -> Conversation:

        conversation = Conversation(
            user_id=user_id,
            title=title
        )

        self.db.add(conversation)
        self.db.flush()

        return conversation


    def get_by_id(
        self,
        conversation_id: UUID,
        user_id: UUID
    ) -> Conversation | None:

        statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        )

        result = self.db.execute(statement)

        return result.scalar_one_or_none()


    def get_by_user_id(
        self,
        user_id: UUID
    ) -> list[Conversation]:

        statement = (
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
        )

        result = self.db.execute(statement)

        return list(result.scalars().all())


    def update_title(
        self,
        conversation_id: UUID,
        user_id: UUID,
        new_title: str
    ) -> Conversation | None:

        conversation = self.get_by_id(
            conversation_id=conversation_id,
            user_id=user_id
        )

        if conversation is None:
            return None

        conversation.title = new_title

        self.db.flush()

        return conversation

    def delete(
        self,
        conversation_id: UUID,
        user_id: UUID
    ) -> bool:

        conversation = self.get_by_id(
            conversation_id=conversation_id,
            user_id=user_id
        )

        if conversation is None:
            return False

        self.db.delete(conversation)
        self.db.flush()

        return True
