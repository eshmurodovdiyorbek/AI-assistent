from datetime import date
from typing import Annotated

from pydantic import (
    BaseModel,
    Field,
    EmailStr,
    ConfigDict,
    StringConstraints,
    field_validator,
)


class RegisterRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
    )

    full_name: str = Field(
        min_length=2,
        max_length=150,
    )

    date_of_birth: date

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128,
    )

    @field_validator("date_of_birth")
    @classmethod
    def validate_date_of_birth(cls, value: date) -> date:

        if value >= date.today():
            raise ValueError("Invalid date of birth")

        return value


class VerifyEmailRequest(BaseModel):

    email: EmailStr

    code: Annotated[
        str,
        StringConstraints(
            min_length=6,
            max_length=6,
            pattern=r"^\d{6}$",
        ),
    ]


class LoginRequest(BaseModel):

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128,
    )


class TokenResponse(BaseModel):

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class ForgotPasswordRequest(BaseModel):

    email: EmailStr


class ResetPasswordRequest(BaseModel):

    email: EmailStr

    code: Annotated[
        str,
        StringConstraints(
            min_length=6,
            max_length=6,
            pattern=r"^\d{6}$",
        ),
    ]

    new_password: str = Field(
        min_length=8,
        max_length=128,
    )