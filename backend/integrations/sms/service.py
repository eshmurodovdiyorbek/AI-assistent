
from backend.integrations.sms.client import SMSClient


class SMSService:

    def __init__(self, client: SMSClient):
        self.client = client

    async def authenticate(self) -> str:
        return await self.client.authenticate()

    async def refresh_token(self) -> str:
        return await self.client.refresh_token()

    async def send_sms(
        self,
        mobile_phone: str,
        message: str,
        callback_url: str | None = None
    ) -> dict:

        if not mobile_phone or not mobile_phone.strip():
            raise ValueError(
                "Telefon raqami mavjud emas."
            )

        phone = "".join(
            char for char in mobile_phone
            if char.isdigit()
        )

        if len(phone) == 9:
            phone = "998" + phone

        if len(phone) != 12 or not phone.startswith("998"):
            raise ValueError(
                "Telefon raqami +998XXXXXXXXX formatida bo'lishi kerak."
            )

        if not message or not message.strip():
            raise ValueError(
                "SMS matni bo'sh bo'lishi mumkin emas."
            )

        if callback_url and not callback_url.startswith(
            ("https://", "http://")
        ):
            raise ValueError(
                "Callback URL noto'g'ri formatda."
            )

        return await self.client.send_sms(
            mobile_phone=phone,
            message=message.strip(),
            callback_url=callback_url
        )

    async def close(self):
        await self.client.close()
