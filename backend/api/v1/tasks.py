
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models.user import User
from backend.database.repositories.task_repository import TaskRepository

from backend.services.task_service import TaskService

from backend.schemas.task import (
    TaskCreateRequest,
    TaskUpdateRequest,
    TaskResponse
)

from backend.config.security import get_current_user


router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)


def get_task_service(
    db: Session = Depends(get_db)
) -> TaskService:

    task_repository = TaskRepository(db)

    return TaskService(
        db=db,
        task_repository=task_repository
    )


@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED
)
def create_task(
    task_data: TaskCreateRequest,
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):

    return task_service.create_task(
        user_id=current_user.id,
        task_data=task_data
    )


@router.get(
    "/",
    response_model=list[TaskResponse]
)
def get_all_tasks(
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):

    return task_service.get_all_tasks(
        user_id=current_user.id
    )


@router.get(
    "/{task_id}",
    response_model=TaskResponse
)
def get_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):

    try:
        return task_service.get_task(
            task_id=task_id,
            user_id=current_user.id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.patch(
    "/{task_id}",
    response_model=TaskResponse
)
def update_task(
    task_id: UUID,
    update_data: TaskUpdateRequest,
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):

    try:
        return task_service.update_task(
            task_id=task_id,
            user_id=current_user.id,
            update_data=update_data
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.patch(
    "/{task_id}/complete",
    response_model=TaskResponse
)
def complete_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):

    try:
        return task_service.complete_task(
            task_id=task_id,
            user_id=current_user.id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.delete(
    "/{task_id}"
)
def delete_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    task_service: TaskService = Depends(get_task_service)
):

    try:
        task_service.delete_task(
            task_id=task_id,
            user_id=current_user.id
        )

        return {
            "message": "Task successfully deleted."
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )
