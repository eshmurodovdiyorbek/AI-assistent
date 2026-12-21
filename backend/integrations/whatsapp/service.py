
from backend.integrations.whatsapp.client import WhatsAppClient


class WhatsAppService:

    def __init__(self, client: WhatsAppClient):
        self.client = client

    async def send_message(
        self,
        to: str,
        message: str
    ) -> dict:

        if not to or not to.strip():
            raise ValueError(
                "Qabul qiluvchining telefon raqami kerak."
            )

        if not message or not message.strip():
            raise ValueError(
                "Xabar matni bo'sh bo'lishi mumkin emas."
            )

        return await self.client.send_message(
            to=to.strip(),
            message=message.strip()
        )

    async def send_template_message(
        self,
        to: str,
        template_name: str,
        language_code: str = "en_US",
        components: list[dict] | None = None
    ) -> dict:

        if not to or not to.strip():
            raise ValueError(
                "Qabul qiluvchining telefon raqami kerak."
            )

        if not template_name or not template_name.strip():
            raise ValueError(
                "Template nomi kerak."
            )

        if not language_code or not language_code.strip():
            raise ValueError(
                "Template tili ko'rsatilishi kerak."
            )

        return await self.client.send_template_message(
            to=to.strip(),
            template_name=template_name.strip(),
            language_code=language_code.strip(),
            components=components
        )

    async def mark_as_read(
        self,
        message_id: str
    ) -> dict:

        if not message_id or not message_id.strip():
            raise ValueError(
                "WhatsApp message ID kerak."
            )

        return await self.client.mark_as_read(
            message_id=message_id.strip()
        )

    async def get_phone_number_info(self) -> dict:

        return await self.client.get_phone_number_info()

    async def close(self):
        await self.client.close()
