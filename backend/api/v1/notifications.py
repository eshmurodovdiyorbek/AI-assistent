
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

from backend.database.repositories.notification_repository import (
    NotificationRepository
)

from backend.services.notification_service import NotificationService

from backend.schemas.notification import (
    NotificationResponse,
    NotificationListResponse,
    NotificationUnreadListResponse,
    NotificationUnreadCountResponse
)

from backend.config.security import get_current_user


router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"]
)


def get_notification_service(
    db: Session = Depends(get_db)
) -> NotificationService:

    notification_repository = NotificationRepository(db)

    return NotificationService(
        db=db,
        notification_repository=notification_repository
    )


@router.get(
    "/",
    response_model=NotificationListResponse
)
def get_all_notifications(
    current_user: User = Depends(get_current_user),
    notification_service: NotificationService = Depends(
        get_notification_service
    )
):

    notifications = notification_service.get_all_notifications(
        user_id=current_user.id
    )

    return NotificationListResponse(
        notifications=notifications,
        total=len(notifications)
    )


@router.get(
    "/unread",
    response_model=NotificationUnreadListResponse
)
def get_unread_notifications(
    current_user: User = Depends(get_current_user),
    notification_service: NotificationService = Depends(
        get_notification_service
    )
):

    notifications = notification_service.get_unread_notifications(
        user_id=current_user.id
    )

    return NotificationUnreadListResponse(
        notifications=notifications,
        total=len(notifications)
    )


@router.get(
    "/unread/count",
    response_model=NotificationUnreadCountResponse
)
def get_unread_count(
    current_user: User = Depends(get_current_user),
    notification_service: NotificationService = Depends(
        get_notification_service
    )
):

    unread_count = notification_service.get_unread_count(
        user_id=current_user.id
    )

    return NotificationUnreadCountResponse(
        unread_count=unread_count
    )


@router.get(
    "/{notification_id}",
    response_model=NotificationResponse
)
def get_notification(
    notification_id: UUID,
    current_user: User = Depends(get_current_user),
    notification_service: NotificationService = Depends(
        get_notification_service
    )
):

    try:
        return notification_service.get_notification(
            notification_id=notification_id,
            user_id=current_user.id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.patch(
    "/{notification_id}/read",
    response_model=NotificationResponse
)
def mark_as_read(
    notification_id: UUID,
    current_user: User = Depends(get_current_user),
    notification_service: NotificationService = Depends(
        get_notification_service
    )
):

    try:
        return notification_service.mark_as_read(
            notification_id=notification_id,
            user_id=current_user.id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.patch("/read-all")
def mark_all_as_read(
    current_user: User = Depends(get_current_user),
    notification_service: NotificationService = Depends(
        get_notification_service
    )
):

    updated_count = notification_service.mark_all_as_read(
        user_id=current_user.id
    )

    return {
        "message": "All notifications marked as read.",
        "updated_count": updated_count
    }


@router.delete("/{notification_id}")
def delete_notification(
    notification_id: UUID,
    current_user: User = Depends(get_current_user),
    notification_service: NotificationService = Depends(
        get_notification_service
    )
):

    deleted = notification_service.delete_notification(
        notification_id=notification_id,
        user_id=current_user.id
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found."
        )

    return {
        "message": "Notification successfully deleted."
    }
