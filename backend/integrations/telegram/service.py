from backend.integrations.telegram.client import TelegramClient

class TelegramService:

    def __init__(self,client: TelegramClient):
        self.client = client

    async def get_bot_info(self) -> dict:
        """
        Telegram bot malumotlar olish
        """

        return await self.client.get_me()

    async def send_message(self,chat_id: int | str, text: str)->dict:
        """
        Userga Telegram orqali xabar yuborish
        """

        if not chat_id:
            raise ValueError("Telegram chat_id mevjud emas.")

        if not text or not text.strip():
            raise ValueError("Xabar matni bo`sh bo`lishi mumkin emas.")

        return await self.client.send_message(chat_id=chat_id, text=text)