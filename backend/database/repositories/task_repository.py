from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models.task import Task

class TaskRepository:

    def __init__(self,db:Session):
        self.db = db

    def create(self,user_id:UUID,task_data:dict) -> Task:
        task = Task(
            user_id= user_id,
            **task_data
        )

        self.db.add(task)
        self.db.flush()
        return task

    def get_by_id(self,task_id:UUID,user_id:UUID) -> Task | None:
        statement = select(Task).where(
            Task.id == task_id,
            Task.user_id == user_id
        )
        result = self.db.execute(statement)
        return result.scalar_one_or_none()

    def get_all_by_user(self,user_id:UUID) -> list[Task]:
        statement =select(Task).where(Task.user_id == user_id).order_by(Task.created_at.desc())
        result = self.db.execute(statement)
        return list(result.scalars().all())

    def update(
            self,
            task_id: UUID,
            user_id: UUID,
            update_data: dict
    ) -> Task | None:

        task = self.get_by_id(task_id, user_id)

        if task is None:
            return None

        allowed_fields = {
            "title",
            "description",
            "due_date",
            "is_completed",
            "priority",
        }

        for key, value in update_data.items():
            if key in allowed_fields:
                setattr(task, key, value)

        self.db.flush()

        return task

    def delete(self,task_id:UUID,user_id:UUID) -> bool:
        task = self.get_by_id(task_id, user_id)

        if task is None:
            return False

        self.db.delete(task)
        self.db.flush()

        return True

    def get_pending(self, user_id: UUID) -> list[Task]:
        statement = (
            select(Task)
            .where(
                Task.user_id == user_id,
                Task.is_completed == (False)
            )
            .order_by(Task.created_at.desc())
        )

        result = self.db.execute(statement)

        return list(result.scalars().all())

    def get_completed(self, user_id: UUID) -> list[Task]:
        statement = (
            select(Task)
            .where(
                Task.user_id == user_id,
                Task.is_completed == (True)
            )
            .order_by(Task.created_at.desc())
        )

        result = self.db.execute(statement)

        return list(result.scalars().all())

