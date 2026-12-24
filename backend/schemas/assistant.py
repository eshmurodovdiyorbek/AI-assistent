from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Field,ConfigDict

class AssistantChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    message: str = Field(
        min_length= 1,
        max_length=10000,
    )

    conversation_id : UUID | None

class AssistantChatResponse(BaseModel):
    conversation_id: UUID
    message_id: UUID
    message: str
    created_at: datetime

class AssistantChatErrorResponse(BaseModel):
    error: str
    detail: str | None = None