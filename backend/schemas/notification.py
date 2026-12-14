from uuid import UUID
from datetime import datetime

from pydantic import ConfigDict, BaseModel

class NotificationResponse(BaseModel):
    id:UUID
    user_id: UUID
    title: str
    message:str
    notification_type:str
    is_read: bool
    created_at: datetime
    read_at: datetime | None

    model_config = ConfigDict(from_attributes=True)

class NotificationListResponse(BaseModel):
    notifications: list[NotificationResponse]
    total: int

class NotificationUnreadListResponse(BaseModel):
    notifications: list[NotificationResponse]
    total: int

class NotificationUnreadCountResponse(BaseModel):
    unread_count: int