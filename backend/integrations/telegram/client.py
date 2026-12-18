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
