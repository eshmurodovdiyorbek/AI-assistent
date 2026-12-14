from uuid import UUID
from sqlalchemy.orm import Session

from backend.database.repositories.task_repository import TaskRepository
from backend.schemas.task import TaskCreateRequest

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


