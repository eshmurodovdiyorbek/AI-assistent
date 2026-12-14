from uuid import UUID
from datetime import datetime, timedelta,timezone
import secrets
import hashlib
import jwt

from backend.config.settings import settings

class TokenService:

    def __init__(self):
        self.secret_key = settings.JWT_SECRET_KEY
        self.algorithm = settings.JWT_ALGORITHM
        self.access_token_expire_minutes = (
            settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    def create_access_token(self, user_id: UUID) -> str:
        now = datetime.now(timezone.utc)

        expire = now + timedelta(
            minutes=self.access_token_expire_minutes
        )

        payload = {
            "sub": str(user_id),
            "iat": now,
            "exp": expire,
            "type": "access",
        }

        token = jwt.encode(
            payload,
            self.secret_key,
            algorithm=self.algorithm
        )

        return token

    def create_refresh_token(self) -> str:
        return secrets.token_urlsafe(64)

    def hash_refresh_token(self,refresh_token: str) -> str:
        return hashlib.sha256(
            refresh_token.encode("utf-8")
        ).hexdigest()

    def verify_refresh_token(self,refresh_token: str, stored_token_hash: str) -> bool:
        incoming_hash = self.hash_refresh_token(refresh_token)

        return secrets.compare_digest(
            incoming_hash,
            stored_token_hash
        )
    """Bu kod forget_password bilan reset_password hali tayyor emas uni 
    otp_service.py tayyor bulgan tayyor qilamiz"""