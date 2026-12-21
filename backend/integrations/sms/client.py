import httpx


class SMSClient:

    BASE_URL = "https://notify.eskiz.uz/api"

    def __init__(
        self,
        email: str,
        password: str,
        sender: str = "4546"
    ):

        if not email or not email.strip():
            raise ValueError(
                "Eskiz email mavjud emas."
            )

        if not password:
            raise ValueError(
                "Eskiz password mavjud emas."
            )

        self.email = email
        self.password = password
        self.sender = sender

        self.access_token = None

        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            timeout=30.0
        )
