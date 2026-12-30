from uuid import UUID
from datetime import datetime, timedelta, timezone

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


    def create_access_token(
        self,
        user_id: UUID,
    ) -> str:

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

        return jwt.encode(
            payload,
            self.secret_key,
            algorithm=self.algorithm,
        )

    def decode_access_token(
        self,
        token: str,
    ) -> UUID:

        if not token:
            raise ValueError("Access token is required.")

        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm],
            )

            if payload.get("type") != "access":
                raise ValueError("Invalid token type.")

            user_id = payload.get("sub")

            if not user_id:
                raise ValueError("User ID is missing.")

            return UUID(user_id)

        except (jwt.InvalidTokenError, ValueError, TypeError) as error:
            raise ValueError("Invalid or expired access token.") from error


    def create_refresh_token(self) -> str:

        return secrets.token_urlsafe(64)

    def hash_refresh_token(
        self,
        refresh_token: str,
    ) -> str:

        if not refresh_token:
            raise ValueError("Refresh token is required.")

        return hashlib.sha256(
            refresh_token.encode("utf-8")
        ).hexdigest()

    def verify_refresh_token(
        self,
        refresh_token: str,
        stored_token_hash: str,
    ) -> bool:

        if not refresh_token or not stored_token_hash:
            return False

        incoming_hash = self.hash_refresh_token(
            refresh_token
        )

        return secrets.compare_digest(
            incoming_hash,
            stored_token_hash,
        )