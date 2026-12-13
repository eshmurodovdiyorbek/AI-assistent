
from uuid import UUID
from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    ConfigDict
)


class MessageCreateRequest(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    content: str = Field(
        min_length=1,
        max_length=10000
    )


class MessageResponse(BaseModel):
    id: UUID
    conversation_id: UUID
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class MessageListResponse(BaseModel):
    messages: list[MessageResponse]
