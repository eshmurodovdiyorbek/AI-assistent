
from uuid import UUID
from datetime import datetime, timedelta

from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from backend.database.models.otp import OTP


class OTPRepository:

    def __init__(self, db: Session):
        self.db = db


    def get_by_user_id(
        self,
        user_id: UUID
    ) -> OTP | None:

        statement = select(OTP).where(
            OTP.user_id == user_id
        )

        result = self.db.execute(statement)

        return result.scalar_one_or_none()


    def create(
        self,
        user_id: UUID,
        otp_data: dict
    ) -> OTP:

        otp = OTP(
            user_id=user_id,
            **otp_data
        )

        self.db.add(otp)
        self.db.flush()

        return otp


    def update(
        self,
        user_id: UUID,
        update_data: dict
    ) -> OTP | None:

        otp = self.get_by_user_id(
            user_id=user_id
        )

        if otp is None:
            return None

        allowed_fields = {
            "code_hash",
            "expires_at",
            "attempts",
            "last_sent_at",
            "window_started_at",
            "send_count",
            "used_at",
            "purpose"
        }

        for key, value in update_data.items():

            if key in allowed_fields:
                setattr(otp, key, value)

        self.db.flush()

        return otp


    def delete_by_user_id(
        self,
        user_id: UUID
    ) -> bool:

        otp = self.get_by_user_id(
            user_id=user_id
        )

        if otp is None:
            return False

        self.db.delete(otp)
        self.db.flush()

        return True


    def delete_expired(
        self,
        now: datetime
    ) -> int:

        rate_limit_cutoff = now - timedelta(hours=1)

        statement = delete(OTP).where(
            OTP.expires_at <= now,
            OTP.window_started_at <= rate_limit_cutoff
        )

        result = self.db.execute(statement)

        self.db.flush()

        return result.rowcount or 0
