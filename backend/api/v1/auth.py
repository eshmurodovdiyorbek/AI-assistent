from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from pydantic import BaseModel, Field, EmailStr
from sqlalchemy.orm import Session

from backend.config.security import get_current_user
from backend.database.connection import get_db
from backend.database.models.user import User

from backend.database.repositories.user_repository import UserRepository
from backend.database.repositories.session_repository import SessionRepository
from backend.database.repositories.otp_repository import OTPRepository

from backend.integrations.email.service import EmailService

from backend.services.auth_service import AuthService
from backend.services.token_service import TokenService
from backend.services.otp_service import OTPService

from backend.schemas.auth import (
    RegisterRequest,
    VerifyEmailRequest,
    LoginRequest,
    TokenResponse,
    ForgotPasswordRequest,
    ResetPasswordRequest
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(min_length=20)


class ResendOTPRequest(BaseModel):
    email: EmailStr


def get_auth_service(
    db: Session = Depends(get_db),
) -> AuthService:

    user_repository = UserRepository(db)
    session_repository = SessionRepository(db)
    otp_repository = OTPRepository(db)

    token_service = TokenService()
    email_service = EmailService()

    otp_service = OTPService(
        db=db,
        otp_repository=otp_repository,
        email_service=email_service,
    )

    return AuthService(
        db=db,
        user_repository=user_repository,
        session_repository=session_repository,
        token_service=token_service,
        otp_service=otp_service,
    )


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
)
async def register(
    user_data: RegisterRequest,
    auth_service: AuthService = Depends(get_auth_service),
):

    try:
        user = await auth_service.register(user_data)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    except RuntimeError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Email service is currently unavailable.",
        )

    return {
        "message": (
            "Registration successful. "
            "Please verify your email address."
        ),
        "user_id": str(user.id),
        "full_name": user.full_name,
        "email": user.email,
        "email_verified": user.email_verified,
    }


@router.post("/verify-email")
def verify_email(
    verification_data: VerifyEmailRequest,
    auth_service: AuthService = Depends(get_auth_service),
):

    user = auth_service.user_repository.get_by_email(
        email=str(verification_data.email).strip().lower(),
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    try:
        auth_service.verify_email(
            user_id=user.id,
            code=verification_data.code,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    return {
        "message": "Email address successfully verified.",
        "email_verified": True,
    }


@router.post("/resend-otp")
async def resend_otp(
    request_data: ResendOTPRequest,
    auth_service: AuthService = Depends(get_auth_service),
):

    try:
        return await auth_service.resend_email_code(
            email=str(request_data.email),
        )

    except ValueError as error:

        error_message = str(error)

        if error_message == "User not found.":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_message,
            )

        if error_message == "Email is already verified.":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=error_message,
            )

        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=error_message,
        )

    except RuntimeError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Email service is currently unavailable.",
        )

@router.post("/forgot-password")
async def forgot_password(
    request_data: ForgotPasswordRequest,
    auth_service: AuthService = Depends(get_auth_service),
):

    try:
        return await auth_service.forgot_password(
            email=str(request_data.email),
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(error),
        )

    except RuntimeError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Email service is currently unavailable.",
        )

@router.post("/reset-password")
def reset_password(
    request_data: ResetPasswordRequest,
    auth_service: AuthService = Depends(get_auth_service),
):

    try:
        auth_service.reset_password(
            email=str(request_data.email),
            code=request_data.code,
            new_password=request_data.new_password,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )

    return {
        "message": "Password successfully reset.",
    }
@router.post(
    "/login",
    response_model=TokenResponse,
)
def login(
    login_data: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
):

    try:
        return auth_service.login(login_data)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
        )


@router.post(
    "/refresh",
    response_model=TokenResponse,
)
def refresh_token(
    request_data: RefreshTokenRequest,
    auth_service: AuthService = Depends(get_auth_service),
):

    try:
        return auth_service.refresh_token(
            refresh_token=request_data.refresh_token,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
        )


@router.post("/logout")
def logout(
    current_user: User = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service),
):

    try:
        auth_service.logout(
            user_id=current_user.id,
        )

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not log out.",
        )

    return {
        "message": "Successfully logged out.",
    }