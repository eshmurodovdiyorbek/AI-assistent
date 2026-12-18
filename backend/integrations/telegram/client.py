import httpx


class TelegramClient:

    BASE_URL = "https://api.telegram.org/bot"

    def __init__(self, bot_token: str):

        if not bot_token:
            raise ValueError("Telegram bot token mavjud emas.")

        self.bot_token = bot_token
        self.base_url = f"{self.BASE_URL}{bot_token}"

        self.client = httpx.AsyncClient(
            timeout=30.0
        )

    async def _request(self,method: str, data: dict | None = None) -> dict:
        url = f"{self.base_url}/{method}"
        try:
            response = await self.client.post(
                url,
                json=data or {}
            )

            response.raise_for_status()

            result = response.json()

            if not result.get("ok"):
                raise ValueError(
                    result.get("description", "Telegram API xatosi.")
                )

            return result["result"]

        except httpx.HTTPError as error:
            raise RuntimeError(
                f"Telegram bilan aloqa xatosi: {error}"
            ) from error

    async def get_me(self)->dict:
        """
        Telegram bot ma`lumotlarni olish.
        """
        return await self._request("getMe")

    async def send_message(self,chat_id: int | str , text: str) -> dict:
        """
        Telegram orqali xabar yuborish.
        """

        if not text or not text.strip():
            raise ValueError("Xabar matni bo`sh bo`lishi mumkin emas.")
        return await self._request(
            method="sendMessage",
            data={
                "chat_id": chat_id,
                "text": text
            }
        )

    async def close(self):
        """
        HTTP client ulanishini yopish
        """
        await self.client.aclose()



