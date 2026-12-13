from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict


class TaskCreateRequest(BaseModel):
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

    due_date: datetime | None = None

class TaskUpdateRequest(BaseModel):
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

    due_date: datetime | None = None

class TaskResponse(BaseModel):
    id: UUID
    title: str
    description: str | None
    due_date: datetime | None
    is_completed: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )
