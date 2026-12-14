from uuid import UUID
from datetime import datetime
from sqlalchemy.orm import Session

from backend.database.repositories.calendar_repository import CalendarRepository
from backend.schemas.calendar import  CalendarEventCreateRequest,CalendarEventUpdateRequest

class CalendarService:
    def __init__(self, db: Session,calendary_repository: CalendarRepository):
        self.db = db
        self.calendar_repository = calendary_repository

    def create_event(self,user_id: UUID,event_data: CalendarEventCreateRequest):
        event = self.calendar_repository.create(
            user_id=user_id,
            event_data=event_data.model_dump()
        )
        self.db.commit()
        self.db.refresh(event)
        return event

    def get_event(self,user_id: UUID,event_id: UUID):
        event = self.calendar_repository.get_by_id(
            event_id=event_id,
            user_id=user_id
        )

        if event is None:
            raise ValueError("Calendar Event not found")
        return event

    def get_all_events(self,user_id: UUID):
        event = self.calendar_repository.get_all_by_user(
            user_id=user_id
        )
        return event

    def update_event(self,user_id: UUID,event_id: UUID,update_data: CalendarEventUpdateRequest):
        event = self.calendar_repository.get_by_id(
            event_id=event_id,
            user_id=user_id
        )

        if event is None:
            raise ValueError("Calendar Event not found")

        update_fields = update_data.model_dump(exclude_unset=True)

        for key, value in update_fields.items():
            setattr(event, key, value)

        self.db.commit()
        self.db.refresh(event)

        return event

    def delete_event(self,user_id:UUID,event_id: UUID) -> bool:
        event = self.calendar_repository.get_by_id(
            event_id=event_id,
            user_id=user_id
        )
        if event is None:
            raise ValueError("Calendar Event not found")

        self.calendar_repository.delete(event_id=event_id,user_id=user_id)
        self.db.commit()
        return True

    def get_events_by_date_range(
            self,
            user_id: UUID,
            start_date: datetime,
            end_date: datetime
    ):
        events = self.calendar_repository.get_by_date_range(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date
        )

        return events