from uuid import UUID
from sqlalchemy.orm import Session

from backend.database.repositories.task_repository import TaskRepository
from backend.schemas.task import TaskCreateRequest, TaskUpdateRequest


class TaskService:
    def __init__(self,db: Session,task_repository: TaskRepository):
        self.db = db
        self.task_repository = task_repository

    def create_task(self,user_id: UUID, task_data: TaskCreateRequest):
        task = self.task_repository.create(
            user_id=user_id,
            task_data=task_data.model_dump()
        )
        self.db.commit()
        self.db.refresh(task)
        return task

    def get_task(self,task_id: UUID,user_id: UUID):
        task = self.task_repository.get_by_id(
            task_id=task_id,
            user_id=user_id
        )
        if task is None:
            raise ValueError("task not found")

        return task

    def get_all_tasks(self,user_id: UUID):
        task = self.task_repository.get_all_by_user(
            user_id = user_id
        )

        if task is None:
            raise ValueError("task not found")

        return task

    def update_task(self,task_id: UUID,user_id: UUID, update_data: TaskUpdateRequest):
        task = self.task_repository.get_by_id(
            task_id=task_id,
            user_id=user_id,
        )
        if task is None:
            raise ValueError("Task not found")

        updated_task = self.task_repository.update(
            task_id=task_id,
            user_id=user_id,
            update_data=update_data.model_dump(exclude_unset=True)
        )

        self.db.commit()
        self.db.refresh(updated_task)

        return updated_task

    def delete_task(self,task_id: UUID,user_id: UUID) -> bool:
        task = self.task_repository.get_by_id(
            task_id=task_id,
            user_id=user_id
        )
        if task is None:
            raise ValueError("Task not found")

        self.task_repository.delete(
            task_id=task_id,
            user_id=user_id
        )
        self.db.commit()
        return True

    def complete_task(self,task_id: UUID,user_id: UUID):
        task = self.task_repository.get_by_id(
            task_id=task_id,
            user_id=user_id
        )

        if task is None:
            raise ValueError("task not found")

        task.is_completed = True

        self.db.commit()
        self.db.refresh(task)

        return task