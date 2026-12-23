
from uuid import UUID
from datetime import datetime
from typing import Literal, Any

from pydantic import BaseModel, ConfigDict, Field

CameraType = Literal["usb", "phone", "ip"]

CameraStatus = Literal[
    "pending",
    "connected",
    "disconnected",
    "error"
]


class CameraCreateRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: str = Field(
        min_length=2,
        max_length=120
    )

    camera_type: CameraType


class CameraUpdateRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=120
    )

    camera_type: CameraType | None = None


class CameraResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: UUID
    user_id: UUID
    name: str
    camera_type: CameraType
    stream_path: str
    status: CameraStatus
    created_at: datetime
    updated_at: datetime


class CameraEventResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True
    )

    id: UUID
    user_id: UUID
    camera_id: UUID

    event_type: str
    description: str

    confidence: float | None = None

    event_metadata: dict[str, Any] = Field(
        validation_alias="event_metadata",
        serialization_alias="metadata"
    )

    detected_at: datetime


StreamStatus = Literal[
    "starting",
    "live",
    "stopping",
    "stopped",
    "error"
]

StreamSourceType = Literal[
    "browser_webrtc",
    "ip_rtsp"
]


class StreamResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: UUID
    user_id: UUID
    camera_id: UUID
    source_type: StreamSourceType
    stream_path: str
    status: StreamStatus
    created_at: datetime
    updated_at: datetime
    error_message: str | None = None
