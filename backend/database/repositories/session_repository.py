from uuid import UUID
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session as DBSession

from backend.database.models.session import Session as UserSession


class SessionRepository:
    def __init__(self, db: DBSession):
        self.db = db

    def get_by_user_id(self, user_id: UUID) -> UserSession | None:
        statement = select(UserSession).where(
            UserSession.user_id == user_id
        )

        result = self.db.execute(statement)
        return result.scalar_one_or_none()

    def get_by_token_hash(self, token_hash: str) -> UserSession | None:
        statement = select(UserSession).where(
            UserSession.refresh_token_hash == token_hash
        )

        result = self.db.execute(statement)
        return result.scalar_one_or_none()

    def create_or_replace(
        self,
        user_id: UUID,
        refresh_token_hash: str,
        expires_at: datetime
    ) -> UserSession:

        session = self.get_by_user_id(user_id)

        if session is None:
            session = UserSession(
                user_id=user_id,
                refresh_token_hash=refresh_token_hash,
                expires_at=expires_at
            )
            self.db.add(session)

        else:
            session.refresh_token_hash = refresh_token_hash
            session.expires_at = expires_at
            session.revoked_at = None
            session.last_used_at = None

        self.db.flush()
        return session

    def revoke(self, user_id: UUID) -> UserSession | None:
        session = self.get_by_user_id(user_id)

        if session is None:
            return None

        session.revoked_at = datetime.now(timezone.utc)

        self.db.flush()
        return session

    def update_last_used(self, user_id: UUID) -> UserSession | None:
        session = self.get_by_user_id(user_id)

        if session is None:
            return None

        session.last_used_at = datetime.now(timezone.utc)

        self.db.flush()
        return session

    def delete_by_user_id(self, user_id: UUID) -> bool:
        session = self.get_by_user_id(user_id)

        if session is None:
            return False

        self.db.delete(session)
        self.db.flush()

        return True


