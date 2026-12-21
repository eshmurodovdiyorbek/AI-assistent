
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
            headers={
                "Accept": "application/json"
            },
            timeout=30.0
        )

    async def _request(
        self,
        method: str,
        endpoint: str,
        form_data: dict | None = None,
        retry_auth: bool = True
    ) -> dict:

        request_files = None

        if form_data:
            request_files = {
                key: (None, str(value))
                for key, value in form_data.items()
                if value is not None
            }

        try:
            response = await self.client.request(
                method=method,
                url=endpoint,
                files=request_files
            )

            if (
                response.status_code == 401
                and self.access_token
                and endpoint not in [
                    "/auth/login",
                    "/auth/refresh"
                ]
                and retry_auth
            ):
                try:
                    await self.refresh_token()

                except RuntimeError:
                    await self.authenticate()

                response = await self.client.request(
                    method=method,
                    url=endpoint,
                    files=request_files
                )

            response.raise_for_status()

            if response.status_code == 204:
                return {}

            return response.json()

        except httpx.HTTPStatusError as error:
            raise RuntimeError(
                f"Eskiz API xatosi: "
                f"{error.response.status_code} - "
                f"{error.response.text}"
            ) from error

        except httpx.HTTPError as error:
            raise RuntimeError(
                f"Eskiz bilan aloqa xatosi: {error}"
            ) from error

    async def authenticate(self) -> str:

        result = await self._request(
            method="POST",
            endpoint="/auth/login",
            form_data={
                "email": self.email,
                "password": self.password
            }
        )

        token = result.get(
            "data", {}
        ).get("token")

        if not token:
            raise RuntimeError(
                "Eskiz serveridan access token olinmadi."
            )

        self.access_token = token

        self.client.headers["Authorization"] = (
            f"Bearer {self.access_token}"
        )

        return self.access_token

    async def refresh_token(self) -> str:

        if not self.access_token:
            raise ValueError(
                "Yangilash uchun access token mavjud emas."
            )

        result = await self._request(
            method="PATCH",
            endpoint="/auth/refresh",
            retry_auth=False
        )

        token = result.get(
            "data", {}
        ).get("token")

        if not token:
            raise RuntimeError(
                "Eskiz tokenni yangilay olmadi."
            )

        self.access_token = token

        self.client.headers["Authorization"] = (
            f"Bearer {self.access_token}"
        )

        return self.access_token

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

        if not 9 <= len(phone) <= 15:
            raise ValueError(
                "Telefon raqami noto'g'ri formatda."
            )

        if not message or not message.strip():
            raise ValueError(
                "SMS matni bo'sh bo'lishi mumkin emas."
            )

        if not self.access_token:
            await self.authenticate()

        form_data = {
            "mobile_phone": phone,
            "message": message.strip(),
            "from": self.sender
        }

        if callback_url:
            form_data["callback_url"] = callback_url

        return await self._request(
            method="POST",
            endpoint="/message/sms/send",
            form_data=form_data
        )

    async def close(self):
        await self.client.aclose()
