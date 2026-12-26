
from uuid import UUID
from datetime import datetime

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models.user import User
from backend.database.repositories.calendar_repository import CalendarRepository

from backend.services.calendar_service import CalendarService

from backend.schemas.calendar import (
    CalendarEventCreateRequest,
    CalendarEventUpdateRequest,
    CalendarEventResponse
)

from backend.config.security import get_current_user


router = APIRouter(
    prefix="/calendar",
    tags=["Calendar"]
)


def get_calendar_service(
    db: Session = Depends(get_db)
) -> CalendarService:

    calendar_repository = CalendarRepository(db)

    return CalendarService(
        db=db,
        calendary_repository=calendar_repository
    )


@router.post(
    "/",
    response_model=CalendarEventResponse,
    status_code=status.HTTP_201_CREATED
)
def create_event(
    event_data: CalendarEventCreateRequest,
    current_user: User = Depends(get_current_user),
    calendar_service: CalendarService = Depends(get_calendar_service)
):

    return calendar_service.create_event(
        user_id=current_user.id,
        event_data=event_data
    )


@router.get(
    "/",
    response_model=list[CalendarEventResponse]
)
def get_all_events(
    current_user: User = Depends(get_current_user),
    calendar_service: CalendarService = Depends(get_calendar_service)
):

    return calendar_service.get_all_events(
        user_id=current_user.id
    )


@router.get(
    "/range",
    response_model=list[CalendarEventResponse]
)
def get_events_by_date_range(
    start_date: datetime,
    end_date: datetime,
    current_user: User = Depends(get_current_user),
    calendar_service: CalendarService = Depends(get_calendar_service)
):

    if start_date.utcoffset() is None or end_date.utcoffset() is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Datetime must include timezone information."
        )

    if end_date <= start_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="End date must be after start date."
        )

    return calendar_service.get_events_by_date_range(
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date
    )


@router.get(
    "/{event_id}",
    response_model=CalendarEventResponse
)
def get_event(
    event_id: UUID,
    current_user: User = Depends(get_current_user),
    calendar_service: CalendarService = Depends(get_calendar_service)
):

    try:
        return calendar_service.get_event(
            user_id=current_user.id,
            event_id=event_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.patch(
    "/{event_id}",
    response_model=CalendarEventResponse
)
def update_event(
    event_id: UUID,
    update_data: CalendarEventUpdateRequest,
    current_user: User = Depends(get_current_user),
    calendar_service: CalendarService = Depends(get_calendar_service)
):

    try:
        return calendar_service.update_event(
            user_id=current_user.id,
            event_id=event_id,
            update_data=update_data
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.delete(
    "/{event_id}"
)
def delete_event(
    event_id: UUID,
    current_user: User = Depends(get_current_user),
    calendar_service: CalendarService = Depends(get_calendar_service)
):

    try:
        calendar_service.delete_event(
            user_id=current_user.id,
            event_id=event_id
        )

        return {
            "message": "Calendar event successfully deleted."
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )
