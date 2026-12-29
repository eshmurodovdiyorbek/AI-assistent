from uuid import UUID
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from datetime import datetime, timedelta,timezone

from backend.config.settings import settings
from backend.schemas.auth import RegisterRequest
from backend.database.repositories.user_repository import UserRepository
from backend.database.repositories.session_repository import SessionRepository
from backend.services.token_service import TokenService
from backend.schemas.auth import LoginRequest,TokenResponse
from backend.services.otp_service import OTPService

class AuthService:
    def __init__(
    self,
    db: Session,
    user_repository: UserRepository,
    session_repository: SessionRepository,
    token_service: TokenService,
    otp_service: OTPService
    ):
        self.db = db
        self.user_repository = user_repository
        self.session_repository = session_repository
        self.token_service = token_service
        self.otp_service = otp_service
        self.password_hasher = PasswordHasher()

    async def register(self,user_data:RegisterRequest):
        existing_phone = self.user_repository.get_by_phone(
            user_data.phone
        )

        if existing_phone:
            raise ValueError("This phone number is already registered")

        existing_email = self.user_repository.get_by_email(
            user_data.email
        )
        if existing_email:
            raise ValueError("This email address is already registered")

        hashed_password = self.password_hasher.hash(
            user_data.password
        )

        user_data_dict = {
            "full_name": user_data.full_name,
            "date_of_birth": user_data.date_of_birth,
            "phone": user_data.phone,
            "email": user_data.email,
            "password_hash": hashed_password,
            "phone_verified": False,
            "email_verified": False,
            "is_active": True,
        }

        try:
            new_user = self.user_repository.create(user_data_dict)

            self.db.commit()
            self.db.refresh(new_user)

        except IntegrityError:
            self.db.rollback()
            raise ValueError(
                "Phone number or email is already registered"
            )

        except Exception:
            self.db.rollback()
            raise

        if settings.PHONE_VERIFICATION_REQUIRED:
            await self.otp_service.send_otp(
                user_id=new_user.id,
                phone=new_user.phone
            )

        return new_user

    def verify_phone(
            self,
            user_id: UUID,
            code: str
    ) -> bool:

        user = self.user_repository.get_by_id(
            user_id=user_id
        )

        if user is None:
            raise ValueError("User not found")

        if user.phone_verified:
            raise ValueError("Phone number is already verified")

        is_verified = self.otp_service.verify_otp(
            user_id=user_id,
            code=code
        )

        if not is_verified:
            raise ValueError("Phone verification failed")

        user.phone_verified = True

        try:
            self.db.commit()
            self.db.refresh(user)

        except Exception:
            self.db.rollback()
            raise

        return True

    def login(self, login_data: LoginRequest) -> TokenResponse:

        user = self.user_repository.get_by_phone(
            login_data.phone
        )

        if user is None:
            raise ValueError("Invalid phone number or password")

        if not user.is_active:
            raise ValueError("This account is inactive")

        if (
                settings.PHONE_VERIFICATION_REQUIRED
                and not user.phone_verified
        ):
            raise ValueError("Phone number is not verified")

        try:
            self.password_hasher.verify(
                user.password_hash,
                login_data.password
            )

        except VerificationError:
            raise ValueError("Invalid phone number or password")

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
                expires_at=expires_at
            )

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer"
        )

    def refresh_token(self, refresh_token: str) -> TokenResponse:

        token_hash = self.token_service.hash_refresh_token(
            refresh_token
        )

        session = self.session_repository.get_by_token_hash(
            token_hash
        )

        if session is None:
            raise ValueError("Invalid refresh token")

        if session.revoked_at is not None:
            raise ValueError("Session has been revoked")

        if session.expires_at <= datetime.now(timezone.utc):
            raise ValueError("Refresh token has expired")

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
                expires_at=new_expires_at
            )

            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        return TokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            token_type="bearer"
        )

    def logout(self, user_id: UUID) -> bool:
        deleted = self.session_repository.delete_by_user_id(user_id)

        if not deleted:
            return False

        self.db.commit()
        return True
