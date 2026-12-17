
from uuid import UUID

from sqlalchemy.orm import Session

from backend.database.models.memory import Memory
from backend.database.repositories.memory_repository import MemoryRepository


class MemoryService:

    def __init__(
        self,
        db: Session,
        memory_repository: MemoryRepository
    ):
        self.db = db
        self.memory_repository = memory_repository

    def create_memory(
        self,
        user_id: UUID,
        content: str,
        memory_type: str
    ) -> Memory:

        memory = self.memory_repository.create(
            user_id=user_id,
            content=content,
            memory_type=memory_type
        )

        self.db.commit()
        self.db.refresh(memory)

        return memory

    def get_memory(
        self,
        memory_id: UUID,
        user_id: UUID
    ) -> Memory:

        memory = self.memory_repository.get_by_id(
            memory_id=memory_id,
            user_id=user_id
        )

        if memory is None:
            raise ValueError("Memory not found")

        return memory

    def get_all_memories(
        self,
        user_id: UUID
    ) -> list[Memory]:

        return self.memory_repository.get_all_by_user(
            user_id=user_id
        )

    def get_memories_by_type(
        self,
        user_id: UUID,
        memory_type: str
    ) -> list[Memory]:

        return self.memory_repository.get_by_type(
            user_id=user_id,
            memory_type=memory_type
        )

    def update_memory(
        self,
        memory_id: UUID,
        user_id: UUID,
        update_data: dict
    ) -> Memory:

        memory = self.memory_repository.update(
            memory_id=memory_id,
            user_id=user_id,
            update_data=update_data
        )

        if memory is None:
            raise ValueError("Memory not found")

        self.db.commit()
        self.db.refresh(memory)

        return memory

    def delete_memory(
        self,
        memory_id: UUID,
        user_id: UUID
    ) -> bool:

        deleted = self.memory_repository.delete(
            memory_id=memory_id,
            user_id=user_id
        )

        if not deleted:
            raise ValueError("Memory not found")

        self.db.commit()

        return True
