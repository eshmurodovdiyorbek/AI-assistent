
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models.user import User
from backend.database.repositories.user_repository import UserRepository

from backend.services.user_service import UserService

from backend.schemas.user import (
    UserUpdateRequest,
    UserResponse
)

from backend.config.security import get_current_user


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


def get_user_service(
    db: Session = Depends(get_db)
) -> UserService:

    user_repository = UserRepository(db)

    return UserService(
        db=db,
        user_repository=user_repository
    )


@router.get(
    "/me",
    response_model=UserResponse
)
def get_profile(
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service)
):

    try:
        return user_service.get_profile(
            user_id=current_user.id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.patch(
    "/me",
    response_model=UserResponse
)
def update_profile(
    update_data: UserUpdateRequest,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service)
):

    try:
        return user_service.update_profile(
            user_id=current_user.id,
            update_data=update_data
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.delete("/me")
def deactivate_account(
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service)
):

    try:
        user_service.deactivate_account(
            user_id=current_user.id
        )

        return {
            "message": "Account successfully deactivated."
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )
