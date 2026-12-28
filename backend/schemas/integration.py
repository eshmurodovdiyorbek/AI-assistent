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
        "sms"
    ] = Field(
        description="Ishlatilishi kerak bo`lgan tashqi platforma"
    )

    action: str = Field(
        min_length=2,
        max_length=100,
        description="Platform action"
    )

    parameters: dict[str, Any] = Field(
        default_factory=dict,
        description="Amalni bajarish uchun kerakli parametrlar"
    )

    requires_connection: bool = Field(
        default=True,
        description="Platformaga ulanish talab qilinishini bildiradi"
    )