from uuid import UUID
from datetime import datetime, timedelta, timezone

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.config.settings import settings

from backend.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
)

from backend.database.repositories.user_repository import UserRepository
from backend.database.repositories.session_repository import SessionRepository

from backend.services.token_service import TokenService
from backend.services.otp_service import OTPService


class AuthService:

    def __init__(
        self,
        db: Session,
        user_repository: UserRepository,
        session_repository: SessionRepository,
        token_service: TokenService,
        otp_service: OTPService,
    ):
        self.db = db
        self.user_repository = user_repository
        self.session_repository = session_repository
        self.token_service = token_service
        self.otp_service = otp_service

        self.password_hasher = PasswordHasher()

    async def register(self, user_data: RegisterRequest):

        email = str(user_data.email).strip().lower()

        existing_user = self.user_repository.get_by_email(
            email=email
        )

        if existing_user:
            raise ValueError(
                "This email address is already registered."
            )

        hashed_password = self.password_hasher.hash(
            user_data.password
        )

        user_data_dict = {
            "full_name": user_data.full_name,
            "date_of_birth": user_data.date_of_birth,
            "email": email,
            "password_hash": hashed_password,
            "email_verified": False,
            "is_active": False,
        }

        try:
            new_user = self.user_repository.create(
                user_data_dict
            )

            self.db.commit()
            self.db.refresh(new_user)

        except IntegrityError:
            self.db.rollback()
            raise ValueError(
                "This email address is already registered."
            )

        except Exception:
            self.db.rollback()
            raise

        await self.otp_service.send_otp(
            user_id=new_user.id,
            email=new_user.email,
        )

        return new_user

    def verify_email(
        self,
        user_id: UUID,
        code: str,
    ) -> bool:

        user = self.user_repository.get_by_id(
            user_id=user_id
        )

        if user is None:
            raise ValueError("User not found.")

        if user.email_verified:
            raise ValueError("Email is already verified.")

        is_verified = self.otp_service.verify_otp(
            user_id=user_id,
            code=code,
        )

        if not is_verified:
            raise ValueError("Email verification failed.")

        user.email_verified = True
        user.is_active = True

        try:
            self.db.commit()
            self.db.refresh(user)

        except Exception:
            self.db.rollback()
            raise

        return True

    async def resend_email_code(
        self,
        email: str,
    ) -> dict:

        normalized_email = email.strip().lower()

        user = self.user_repository.get_by_email(
            email=normalized_email
        )

        if user is None:
            raise ValueError("User not found.")

        if user.email_verified:
            raise ValueError("Email is already verified.")

        return await self.otp_service.send_otp(
            user_id=user.id,
            email=user.email,
        )

    async def forgot_password(
            self,
            email: str,
    ) -> dict:

        normalized_email = email.strip().lower()

        user = self.user_repository.get_by_email(
            email=normalized_email
        )

        if (
                user is None
                or not user.email_verified
                or not user.is_active
        ):
            return {
                "message": (
                    "If the account exists, "
                    "a password reset code has been sent."
                )
            }

        await self.otp_service.send_otp(
            user_id=user.id,
            email=user.email,
            purpose="password_reset",
        )

        return {
            "message": (
                "If the account exists, "
                "a password reset code has been sent."
            )
        }

    def reset_password(
            self,
            email: str,
            code: str,
            new_password: str,
    ) -> bool:

        normalized_email = email.strip().lower()

        user = self.user_repository.get_by_email(
            email=normalized_email
        )

        if user is None:
            raise ValueError(
                "Invalid email or verification code."
            )

        if not user.email_verified or not user.is_active:
            raise ValueError(
                "This account cannot reset its password."
            )

        self.otp_service.verify_otp(
            user_id=user.id,
            code=code,
            purpose="password_reset",
        )

        try:

            hashed_password = self.password_hasher.hash(
                new_password
            )

            user.password_hash = hashed_password

            self.session_repository.delete_by_user_id(
                user_id=user.id
            )

            self.db.commit()

        except Exception:

            self.db.rollback()
            raise

        return True

    def login(
        self,
        login_data: LoginRequest,
    ) -> TokenResponse:

        email = str(login_data.email).strip().lower()

        user = self.user_repository.get_by_email(
            email=email
        )

        if user is None:
            raise ValueError(
                "Invalid email or password."
            )

        try:
            self.password_hasher.verify(
                user.password_hash,
                login_data.password,
            )

        except VerificationError:
            raise ValueError(
                "Invalid email or password."
            )

        if not user.is_active:
            raise ValueError(
                "This account is inactive."
            )

        if not user.email_verified:
            raise ValueError(
                "Email address is not verified."
            )

        access_token = self.token_service.create_access_token(
            user.id
        )

        refresh_token = self.token_service.create_refresh_token()

        refresh_token_hash = self.token_service.hash_refresh_token(
            refresh_token
        )

        expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )

        try:
            self.session_repository.create_or_replace(
                user_id=user.id,
                refresh_token_hash=refresh_token_hash,
                expires_at=expires_at,
            )

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
        )



    def refresh_token(
        self,
        refresh_token: str,
    ) -> TokenResponse:

        token_hash = self.token_service.hash_refresh_token(
            refresh_token
        )

        session = self.session_repository.get_by_token_hash(
            token_hash
        )

        if session is None:
            raise ValueError("Invalid refresh token.")

        if session.revoked_at is not None:
            raise ValueError("Session has been revoked.")

        if session.expires_at <= datetime.now(timezone.utc):
            raise ValueError("Refresh token has expired.")

        new_access_token = self.token_service.create_access_token(
            session.user_id
        )

        new_refresh_token = self.token_service.create_refresh_token()

        new_refresh_token_hash = self.token_service.hash_refresh_token(
            new_refresh_token
        )

        new_expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )

        try:
            self.session_repository.create_or_replace(
                user_id=session.user_id,
                refresh_token_hash=new_refresh_token_hash,
                expires_at=new_expires_at,
            )

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        return TokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            token_type="bearer",
        )



    def logout(self, user_id: UUID) -> bool:

        try:
            deleted = self.session_repository.delete_by_user_id(
                user_id=user_id
            )

            if not deleted:
                return False

            self.db.commit()
            return True

        except Exception:
            self.db.rollback()
            raise