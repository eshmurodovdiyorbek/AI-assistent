from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    field_validator,
    model_validator
)


class CalendarEventCreateRequest(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    title: str = Field(
        min_length=2,
        max_length=255
    )

    description: str | None = Field(
        default=None,
        max_length=2000
    )

    start_time: datetime

    end_time: datetime | None = None

    location: str | None = Field(
        default=None,
        max_length=255
    )

    is_all_day: bool = False

    @field_validator("start_time", "end_time")
    @classmethod
    def validate_timezone(
        cls,
        value: datetime | None
    ) -> datetime | None:
        if value is not None and value.utcoffset() is None:
            raise ValueError("Datetime must include timezone information")
        return value

    @model_validator(mode="after")
    def validate_event_time(self):
        if (
            self.end_time is not None
            and self.end_time <= self.start_time
        ):
            raise ValueError("End time must be after start time")

        return self


class CalendarEventUpdateRequest(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    title: str | None = Field(
        default=None,
        min_length=2,
        max_length=255
    )

    description: str | None = Field(
        default=None,
        max_length=2000
    )

    start_time: datetime | None = None

    end_time: datetime | None = None

    location: str | None = Field(
        default=None,
        max_length=255
    )

    is_all_day: bool | None = None

    @field_validator("start_time", "end_time")
    @classmethod
    def validate_timezone(
        cls,
        value: datetime | None
    ) -> datetime | None:
        if value is not None and value.utcoffset() is None:
            raise ValueError("Datetime must include timezone information")
        return value

    @model_validator(mode="after")
    def validate_event_time(self):
        if (
            self.start_time is not None
            and self.end_time is not None
            and self.end_time <= self.start_time
        ):
            raise ValueError("End time must be after start time")

        return self


class CalendarEventResponse(BaseModel):
    id: UUID
    title: str
    description: str | None
    start_time: datetime
    end_time: datetime | None
    location: str | None
    is_all_day: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )
