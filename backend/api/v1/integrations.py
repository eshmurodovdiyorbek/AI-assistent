from datetime import datetime
from typing import Literal
from uuid import UUID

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


class IntegrationConnectRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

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

    integration_connection_repository = (
        IntegrationConnectionRepository(db)
    )

    return IntegrationConnectionService(
        db=db,
        integration_connection_repository=(
            integration_connection_repository
        )
    )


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