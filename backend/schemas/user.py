from pydantic import BaseModel, Field,ConfigDict,EmailStr
from uuid import UUID
from datetime import date, datetime

class UserUpdateRequest(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    full_name:  str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )


class UserResponse(BaseModel):
    id: UUID
    full_name: str
    date_of_birth: date
    phone: str
    email: EmailStr
    phone_verified: bool
    email_verified: bool
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )
