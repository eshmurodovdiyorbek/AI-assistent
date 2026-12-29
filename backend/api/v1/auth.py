
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models.user import User

from backend.database.repositories.user_repository import UserRepository
from backend.database.repositories.session_repository import SessionRepository
from backend.database.repositories.otp_repository import OTPRepository

from backend.services.auth_service import AuthService
from backend.services.token_service import TokenService
from backend.services.otp_service import OTPService

from backend.integrations.sms.client import SMSClient
from backend.integrations.sms.service import SMSService

from backend.config.settings import settings
from backend.config.security import get_current_user

from backend.schemas.auth import (
    RegisterRequest,
    VerifyPhoneRequest,
    LoginRequest,
    TokenResponse
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(min_length=20)


class ResendOTPRequest(BaseModel):
    phone: str = Field(
        pattern=r"^\+[1-9]\d{7,14}$"
    )


class SMSNotConfiguredService:

    async def send_sms(
        self,
        mobile_phone: str,
        message: str,
        callback_url: str | None = None
    ) -> dict:

        raise RuntimeError(
            "Eskiz SMS credentials are not configured."
        )


async def get_sms_service():

    if not settings.ESKIZ_EMAIL or not settings.ESKIZ_PASSWORD:
        yield SMSNotConfiguredService()
        return

    sms_client = SMSClient(
        email=settings.ESKIZ_EMAIL,
        password=settings.ESKIZ_PASSWORD,
        sender=settings.ESKIZ_SENDER
    )

    sms_service = SMSService(
        client=sms_client
    )

    try:
        yield sms_service

    finally:
        await sms_service.close()


def get_auth_service(
    db: Session = Depends(get_db),
    sms_service: SMSService = Depends(get_sms_service)
) -> AuthService:

    user_repository = UserRepository(db)

    session_repository = SessionRepository(db)

    otp_repository = OTPRepository(db)

    token_service = TokenService()

    otp_service = OTPService(
        db=db,
        otp_repository=otp_repository,
        sms_service=sms_service
    )

    return AuthService(
        db=db,
        user_repository=user_repository,
        session_repository=session_repository,
        token_service=token_service,
        otp_service=otp_service
    )


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED
)
async def register(
    user_data: RegisterRequest,
    auth_service: AuthService = Depends(get_auth_service)
):

    try:
        user = await auth_service.register(user_data)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

    except RuntimeError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="SMS service is currently unavailable."
        )

    return {
        "message": (
            "Registration successful. Verify your phone number."
            if settings.PHONE_VERIFICATION_REQUIRED
            else "Registration successful. You can now sign in."
        ),
        "user_id": str(user.id),
        "full_name": user.full_name,
        "phone": user.phone,
        "email": user.email,
        "phone_verified": user.phone_verified,
        "phone_verification_required": settings.PHONE_VERIFICATION_REQUIRED
    }


@router.post("/verify-phone")
def verify_phone(
    verification_data: VerifyPhoneRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    if not settings.PHONE_VERIFICATION_REQUIRED:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Phone verification is currently disabled."
        )
    user = auth_service.user_repository.get_by_phone(
        phone=verification_data.phone
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found."
        )

    try:
        auth_service.verify_phone(
            user_id=user.id,
            code=verification_data.code
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

    return {
        "message": "Phone number successfully verified."
    }


@router.post("/resend-otp")
async def resend_otp(
    request_data: ResendOTPRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    if not settings.PHONE_VERIFICATION_REQUIRED:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Phone verification is currently disabled."
        )
    user = auth_service.user_repository.get_by_phone(
        phone=request_data.phone
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found."
        )

    if user.phone_verified:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Phone number is already verified."
        )

    try:
        result = await auth_service.otp_service.send_otp(
            user_id=user.id,
            phone=user.phone
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(error)
        )

    except RuntimeError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="SMS service is currently unavailable."
        )


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    login_data: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service)
):

    try:
        return auth_service.login(login_data)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error)
        )


@router.post(
    "/refresh",
    response_model=TokenResponse
)
def refresh_token(
    request_data: RefreshTokenRequest,
    auth_service: AuthService = Depends(get_auth_service)
):

    try:
        return auth_service.refresh_token(
            refresh_token=request_data.refresh_token
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error)
        )


@router.post("/logout")
def logout(
    current_user: User = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service)
):

    try:
        auth_service.logout(
            user_id=current_user.id
        )

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not log out."
        )

    return {
        "message": "Successfully logged out."
    }
