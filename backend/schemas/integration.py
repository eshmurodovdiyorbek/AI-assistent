from typing import Literal , Any

from pydantic import BaseModel , Field

class IntegrationDecision(BaseModel):
    platform: Literal[
        "telegram",
        "youtube",
        "instagram",
        "linkedin",
        "github",
        "gmail",
        "google_calendar",
        "whatsapp",
        "google_drive",
        "camera",
        "sms"
    ]

    action: str = Field(
        min_length=2,
        max_length=100,
    )

    parameters: dict[str, Any] = Field(
        default_factory=dict,
    )

    requires_connection: bool = True