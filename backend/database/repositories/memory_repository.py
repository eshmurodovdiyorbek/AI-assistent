
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session as DBSession

from backend.database.models.memory import Memory


class MemoryRepository:

    def __init__(self, db: DBSession):
        self.db = db

    def create(
        self,
        user_id: UUID,
        content: str,
        memory_type: str
    ) -> Memory:

        memory = Memory(
            user_id=user_id,
            content=content,
            memory_type=memory_type
        )

        self.db.add(memory)
        self.db.flush()

        return memory

    def get_by_id(
        self,
        memory_id: UUID,
        user_id: UUID
    ) -> Memory | None:

        statement = select(Memory).where(
            Memory.id == memory_id,
            Memory.user_id == user_id
        )

        result = self.db.execute(statement)

        return result.scalar_one_or_none()

    def get_all_by_user(
        self,
        user_id: UUID
    ) -> list[Memory]:

        statement = (
            select(Memory)
            .where(Memory.user_id == user_id)
            .order_by(Memory.created_at.desc())
        )

        result = self.db.execute(statement)

        return list(result.scalars().all())

    def get_by_type(
        self,
        user_id: UUID,
        memory_type: str
    ) -> list[Memory]:

        statement = (
            select(Memory)
            .where(
                Memory.user_id == user_id,
                Memory.memory_type == memory_type
            )
            .order_by(Memory.created_at.desc())
        )

        result = self.db.execute(statement)

        return list(result.scalars().all())

    def update(
        self,
        memory_id: UUID,
        user_id: UUID,
        update_data: dict
    ) -> Memory | None:

        memory = self.get_by_id(
            memory_id=memory_id,
            user_id=user_id
        )

        if memory is None:
            return None

        for key, value in update_data.items():
            setattr(memory, key, value)

        self.db.flush()

        return memory

    def delete(
        self,
        memory_id: UUID,
        user_id: UUID
    ) -> bool:

        memory = self.get_by_id(
            memory_id=memory_id,
            user_id=user_id
        )

        if memory is None:
            return False

        self.db.delete(memory)
        self.db.flush()

        return True
