import secrets

from uuid import UUID
from datetime import datetime, timedelta, timezone
from typing import Protocol

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError

from sqlalchemy.orm import Session

from backend.database.repositories.otp_repository import OTPRepository


class EmailSender(Protocol):

    async def send_email(
        self,
        recipient: str,
        subject: str,
        body: str,
    ) -> None:
        ...


class OTPService:

    OTP_LENGTH = 6

    OTP_EXPIRE_MINUTES = 5

    RESEND_COOLDOWN_SECONDS = 60

    MAX_SENDS_PER_HOUR = 3

    MAX_ATTEMPTS = 5

    def __init__(
        self,
        db: Session,
        otp_repository: OTPRepository,
        email_service: EmailSender,
    ):
        self.db = db
        self.otp_repository = otp_repository
        self.email_service = email_service

        self.password_hasher = PasswordHasher()


    @staticmethod
    def _generate_otp() -> str:

        code = secrets.randbelow(
            10 ** OTPService.OTP_LENGTH
        )

        return str(code).zfill(
            OTPService.OTP_LENGTH
        )


    def _hash_otp(self, code: str) -> str:

        return self.password_hasher.hash(code)


    def _verify_otp(
        self,
        code: str,
        code_hash: str,
    ) -> bool:

        try:
            return self.password_hasher.verify(
                code_hash,
                code,
            )

        except VerificationError:
            return False

    async def send_otp(
            self,
            user_id: UUID,
            email: str,
            purpose: str = "email_verification",
    ) -> dict:

        allowed_purposes = {
            "email_verification",
            "password_reset",
        }

        if purpose not in allowed_purposes:
            raise ValueError(
                "OTP purpose noto'g'ri."
            )

        now = datetime.now(timezone.utc)

        otp = self.otp_repository.get_by_user_id(
            user_id=user_id
        )

        if otp is not None:

            next_send_time = (
                    otp.last_sent_at
                    + timedelta(
                seconds=self.RESEND_COOLDOWN_SECONDS
            )
            )

            if now < next_send_time:
                remaining = int(
                    (next_send_time - now).total_seconds()
                )

                raise ValueError(
                    f"Yangi kod yuborish uchun "
                    f"{remaining} soniya kuting."
                )

        if otp is not None:

            hour_end = (
                    otp.window_started_at
                    + timedelta(hours=1)
            )

            if now < hour_end:

                if otp.send_count >= self.MAX_SENDS_PER_HOUR:
                    remaining = int(
                        (hour_end - now).total_seconds()
                    )

                    raise ValueError(
                        f"Email yuborish limiti tugadi. "
                        f"{remaining} soniyadan keyin urinib ko'ring."
                    )

                send_count = otp.send_count + 1

                window_started_at = otp.window_started_at

            else:

                send_count = 1
                window_started_at = now

        else:

            send_count = 1
            window_started_at = now

        code = self._generate_otp()

        code_hash = self._hash_otp(code)

        expires_at = now + timedelta(
            minutes=self.OTP_EXPIRE_MINUTES
        )

        # 6. OTP ma'lumotlarini tayyorlash
        otp_data = {
            "code_hash": code_hash,
            "expires_at": expires_at,
            "attempts": 0,
            "last_sent_at": now,
            "window_started_at": window_started_at,
            "send_count": send_count,
            "used_at": None,
            "purpose": purpose,
        }

        try:

            if otp is not None:

                self.otp_repository.update(
                    user_id=user_id,
                    update_data=otp_data,
                )

            else:

                self.otp_repository.create(
                    user_id=user_id,
                    otp_data=otp_data,
                )

            if purpose == "email_verification":

                subject = "Diyorbek AI - Email verification"

                body = f"""
    Hello!

    Welcome to Diyorbek AI.

    Your email verification code:

    {code}

    This code expires in {self.OTP_EXPIRE_MINUTES} minutes.

    Please do not share this code with anyone.

    Diyorbek AI Team
    """

            else:

                subject = "Diyorbek AI - Password reset"

                body = f"""
    Hello!

    You requested to reset your Diyorbek AI password.

    Your password reset code:

    {code}

    This code expires in {self.OTP_EXPIRE_MINUTES} minutes.

    If you did not request this action, please ignore this email.

    Please do not share this code with anyone.

    Diyorbek AI Team
    """

            await self.email_service.send_email(
                recipient=email,
                subject=subject,
                body=body,
            )

            self.db.commit()

        except Exception:

            self.db.rollback()
            raise

        return {
            "message": (
                "Verification code sent to your email."
                if purpose == "email_verification"
                else "Password reset code sent to your email."
            ),
            "expires_in_seconds": (
                    self.OTP_EXPIRE_MINUTES * 60
            ),
            "resend_after_seconds": (
                self.RESEND_COOLDOWN_SECONDS
            ),
        }

    def verify_otp(
            self,
            user_id: UUID,
            code: str,
            purpose: str = "email_verification",
    ) -> bool:

        # 1. Purpose tekshirish
        allowed_purposes = {
            "email_verification",
            "password_reset",
        }

        if purpose not in allowed_purposes:
            raise ValueError(
                "OTP purpose noto'g'ri."
            )

        if (
                not isinstance(code, str)
                or len(code) != self.OTP_LENGTH
                or not code.isdigit()
        ):
            raise ValueError(
                "OTP kod 6 ta raqamdan iborat bo'lishi kerak."
            )

        otp = self.otp_repository.get_by_user_id(
            user_id=user_id
        )

        if otp is None:
            raise ValueError(
                "Tasdiqlash kodi topilmadi."
            )

        if otp.purpose != purpose:
            raise ValueError(
                "Bu kod ushbu amal uchun mo'ljallanmagan."
            )

        if otp.used_at is not None:
            raise ValueError(
                "Ushbu kod ishlatilgan yoki bloklangan. "
                "Yangi kod so'rang."
            )

        now = datetime.now(timezone.utc)

        if now >= otp.expires_at:
            raise ValueError(
                "Tasdiqlash kodining muddati tugagan. "
                "Yangi kod so'rang."
            )

        if otp.attempts >= self.MAX_ATTEMPTS:
            raise ValueError(
                "Urinishlar limiti tugagan. "
                "Yangi kod so'rang."
            )

        is_valid = self._verify_otp(
            code=code,
            code_hash=otp.code_hash,
        )

        if not is_valid:

            new_attempts = otp.attempts + 1

            update_data = {
                "attempts": new_attempts
            }

            if new_attempts >= self.MAX_ATTEMPTS:
                update_data["used_at"] = now

            try:
                self.otp_repository.update(
                    user_id=user_id,
                    update_data=update_data,
                )

                self.db.commit()

            except Exception:
                self.db.rollback()
                raise

            if new_attempts >= self.MAX_ATTEMPTS:
                raise ValueError(
                    "5 marta noto'g'ri kod kiritildi. "
                    "Yangi kod so'rang."
                )

            raise ValueError(
                f"OTP kod noto'g'ri. "
                f"Qolgan urinishlar: "
                f"{self.MAX_ATTEMPTS - new_attempts}"
            )

        self.otp_repository.delete_by_user_id(
            user_id=user_id
        )

        return True