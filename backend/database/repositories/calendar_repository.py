from uuid import UUID
from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from backend.database.models.calendar_event import CalendarEvent

class CalendarRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self,user_id:UUID,event_data:dict) -> CalendarEvent:
        event = CalendarEvent(
            user_id= user_id,
            **event_data
        )
        self.db.add(event)
        self.db.flush()
        return event

    def get_by_id(self,event_id:UUID,user_id:UUID) -> CalendarEvent | None:

        statement = select(CalendarEvent).where(
            CalendarEvent.id == event_id,
            CalendarEvent.user_id == user_id
        )
        result = self.db.execute(statement)

        return result.scalar_one_or_none()

    def get_all_by_user(self,user_id:UUID) -> list[CalendarEvent]:

        statement =(select(CalendarEvent)
        .where(CalendarEvent.user_id == user_id)
        .order_by(CalendarEvent.start_time.desc())
        )

        result = self.db.execute(statement)

        return list(result.scalars().all())

    def get_by_date_range(self,user_id:UUID,start_date:datetime,end_date:datetime) -> list[CalendarEvent]:

        statement = (select(CalendarEvent)
        .where(
            CalendarEvent.user_id == user_id,
            CalendarEvent.start_time < end_date,
            func.coalesce(
                CalendarEvent.end_time,
                CalendarEvent.start_time
            ) > start_date
        ) .order_by(CalendarEvent.start_time.asc())
        )

        result = self.db.execute(statement)

        return list(result.scalars().all())

    def update(self,event_id:UUID,user_id:UUID,update_data: dict) -> CalendarEvent | None:
        event = self.get_by_id(event_id,user_id)

        if event is None:
            return None

        allowed_fields = {
            "title",
            "description",
            "start_time",
            "end_time",
            "location",
            "is_all_day"
        }

        for key, value in update_data.items():
            if key in allowed_fields:
                setattr(event, key, value)

        self.db.flush()

        return event

    def delete(self,event_id:UUID,user_id:UUID) -> bool:
        event = self.get_by_id(event_id,user_id)
        if event is None:
            return False

        self.db.delete(event)
        self.db.flush()
        return True

