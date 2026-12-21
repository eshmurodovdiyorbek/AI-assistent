
import httpx


class WhatsAppClient:

    BASE_URL = "https://graph.facebook.com/v27.0"

    def __init__(
        self,
        access_token: str,
        phone_number_id: str
    ):

        if not access_token:
            raise ValueError(
                "WhatsApp access token mavjud emas."
            )

        if not phone_number_id:
            raise ValueError(
                "WhatsApp phone number ID mavjud emas."
            )

        self.access_token = access_token
        self.phone_number_id = phone_number_id

        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            headers={
                "Authorization": f"Bearer {self.access_token}",
                "Accept": "application/json",
                "Content-Type": "application/json"
            },
            timeout=30.0
        )

    async def _request(
        self,
        method: str,
        endpoint: str,
        params: dict | None = None,
        data: dict | None = None
    ) -> dict:

        try:
            response = await self.client.request(
                method=method,
                url=endpoint,
                params=params,
                json=data
            )

            response.raise_for_status()

            if response.status_code == 204:
                return {}

            return response.json()

        except httpx.HTTPStatusError as error:
            raise RuntimeError(
                f"WhatsApp API xatosi: "
                f"{error.response.status_code} - "
                f"{error.response.text}"
            ) from error

        except httpx.HTTPError as error:
            raise RuntimeError(
                f"WhatsApp bilan aloqa xatosi: {error}"
            ) from error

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

        return await self._request(
            method="POST",
            endpoint=f"/{self.phone_number_id}/messages",
            data={
                "messaging_product": "whatsapp",
                "recipient_type": "individual",
                "to": to,
                "type": "text",
                "text": {
                    "body": message
                }
            }
        )

    async def close(self):
        await self.client.aclose()
