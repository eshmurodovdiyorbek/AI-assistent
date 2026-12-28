
from datetime import datetime, timedelta, timezone
from typing import Literal
from uuid import UUID
from urllib.parse import urlencode
import secrets

import httpx
import jwt

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr
)

from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models.user import User

from backend.config.security import get_current_user
from backend.config.settings import settings

from backend.database.repositories.integration_connection_repository import (
    IntegrationConnectionRepository
)

from backend.services.integration_connection_service import (
    IntegrationConnectionService
)


router = APIRouter(
    prefix="/integrations",
    tags=["Integrations"]
)


IntegrationPlatform = Literal[
    "telegram",
    "youtube",
    "instagram",
    "linkedin",
    "github",
    "gmail",
    "google_calendar",
    "whatsapp"
]


GMAIL_SCOPE = "https://www.googleapis.com/auth/gmail.readonly"

GOOGLE_AUTH_URL = (
    "https://accounts.google.com/o/oauth2/v2/auth"
)

GOOGLE_TOKEN_URL = (
    "https://oauth2.googleapis.com/token"
)

GMAIL_PROFILE_URL = (
    "https://gmail.googleapis.com/gmail/v1/users/me/profile"
)


class IntegrationConnectRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    account_id: str | None = Field(
        default=None,
        max_length=255
    )

    account_name: str | None = Field(
        default=None,
        max_length=255
    )

    access_token: SecretStr

    refresh_token: SecretStr | None = None

    scopes: list[str] = Field(
        default_factory=list
    )

    expires_at: datetime | None = None


class IntegrationConnectionResponse(BaseModel):

    id: UUID
    platform: IntegrationPlatform
    account_id: str | None
    account_name: str | None
    scopes: list[str]
    expires_at: datetime | None
    is_connected: bool
    connected_at: datetime


def get_integration_connection_service(
    db: Session = Depends(get_db)
) -> IntegrationConnectionService:

    repository = IntegrationConnectionRepository(db)

    return IntegrationConnectionService(
        db=db,
        integration_connection_repository=repository
    )


@router.get("/gmail/authorize")
def gmail_authorize(
    current_user: User = Depends(get_current_user)
):

    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Google OAuth credentials sozlanmagan."
        )

    now = datetime.now(timezone.utc)

    state = jwt.encode(
        {
            "sub": str(current_user.id),
            "type": "gmail_oauth_state",
            "iat": now,
            "exp": now + timedelta(minutes=10),
            "nonce": secrets.token_urlsafe(24)
        },
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": GMAIL_SCOPE,
        "access_type": "offline",
        "include_granted_scopes": "true",
        "prompt": "consent",
        "state": state
    }

    authorization_url = (
        f"{GOOGLE_AUTH_URL}?{urlencode(params)}"
    )

    return {
        "authorization_url": authorization_url
    }


@router.get("/gmail/callback")
async def gmail_callback(
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
    db: Session = Depends(get_db)
):

    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Google ruxsat bermadi: {error}"
        )

    if not code or not state:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Google OAuth code yoki state mavjud emas."
        )

    try:

        state_data = jwt.decode(
            state,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )

        if state_data.get("type") != "gmail_oauth_state":
            raise ValueError("Noto'g'ri OAuth state turi.")

        user_id = UUID(state_data["sub"])

    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OAuth state noto'g'ri yoki muddati tugagan."
        )

    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Google OAuth credentials sozlanmagan."
        )

    token_request_data = {
        "code": code,
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code"
    }

    try:

        async with httpx.AsyncClient(timeout=20.0) as client:

            token_response = await client.post(
                GOOGLE_TOKEN_URL,
                data=token_request_data
            )

            if token_response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail="Google token olish jarayonida xatolik."
                )

            token_data = token_response.json()

            access_token = token_data.get("access_token")

            if not access_token:
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail="Google access token qaytarmadi."
                )

            profile_response = await client.get(
                GMAIL_PROFILE_URL,
                headers={
                    "Authorization": f"Bearer {access_token}"
                }
            )

            if profile_response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail="Gmail profilini olish muvaffaqiyatsiz."
                )

            profile_data = profile_response.json()

    except httpx.RequestError:

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Google serveriga ulanishda xatolik."
        )

    email_address = profile_data.get("emailAddress")

    if not email_address:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gmail email manzili aniqlanmadi."
        )

    repository = IntegrationConnectionRepository(db)

    integration_service = IntegrationConnectionService(
        db=db,
        integration_connection_repository=repository
    )

    old_credentials = (
        integration_service.get_connection_credentials(
            user_id=user_id,
            platform="gmail"
        )
    )

    refresh_token = (
        token_data.get("refresh_token")
        or (
            old_credentials.get("refresh_token")
            if old_credentials
            else None
        )
    )

    granted_scopes = token_data.get("scope", "").split()

    if GMAIL_SCOPE not in granted_scopes:
        granted_scopes.append(GMAIL_SCOPE)

    expires_in = int(
        token_data.get("expires_in", 3600)
    )

    expires_at = (
        datetime.now(timezone.utc)
        + timedelta(seconds=expires_in)
    )

    try:

        connection = integration_service.connect_platform(
            user_id=user_id,
            connection_data={
                "platform": "gmail",
                "account_id": email_address,
                "account_name": email_address,
                "access_token": access_token,
                "refresh_token": refresh_token,
                "scopes": granted_scopes,
                "expires_at": expires_at,
                "is_connected": True
            }
        )

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Gmail ulanishini saqlashda xatolik."
        )

    return {
        "message": "Gmail muvaffaqiyatli ulandi.",
        "connection": connection
    }


@router.post(
    "/{platform}/connect",
    response_model=IntegrationConnectionResponse,
    status_code=status.HTTP_200_OK
)
def connect_platform(
    platform: IntegrationPlatform,
    request_data: IntegrationConnectRequest,
    current_user: User = Depends(get_current_user),
    integration_service: IntegrationConnectionService = Depends(
        get_integration_connection_service
    )
):

    connection_data = request_data.model_dump(
        exclude_unset=True,
        exclude={
            "access_token",
            "refresh_token"
        }
    )

    connection_data["platform"] = platform

    connection_data["access_token"] = (
        request_data.access_token.get_secret_value()
    )

    if request_data.refresh_token is not None:
        connection_data["refresh_token"] = (
            request_data.refresh_token.get_secret_value()
        )

    try:

        return integration_service.connect_platform(
            user_id=current_user.id,
            connection_data=connection_data
        )

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


@router.get(
    "/",
    response_model=list[IntegrationConnectionResponse]
)
def get_all_connections(
    current_user: User = Depends(get_current_user),
    integration_service: IntegrationConnectionService = Depends(
        get_integration_connection_service
    )
):

    return integration_service.get_all_connections(
        user_id=current_user.id
    )


@router.get(
    "/{platform}",
    response_model=IntegrationConnectionResponse
)
def get_connection(
    platform: IntegrationPlatform,
    current_user: User = Depends(get_current_user),
    integration_service: IntegrationConnectionService = Depends(
        get_integration_connection_service
    )
):

    connection = integration_service.get_connection(
        user_id=current_user.id,
        platform=platform
    )

    if connection is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Platforma ulanishi topilmadi."
        )

    return connection


@router.delete(
    "/{platform}",
    status_code=status.HTTP_200_OK
)
def disconnect_platform(
    platform: IntegrationPlatform,
    current_user: User = Depends(get_current_user),
    integration_service: IntegrationConnectionService = Depends(
        get_integration_connection_service
    )
):

    disconnected = integration_service.disconnect_platform(
        user_id=current_user.id,
        platform=platform
    )

    if not disconnected:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Platforma ulanishi topilmadi."
        )

    return {
        "message": f"{platform} platformasi uzildi."
    }
