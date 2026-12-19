import httpx
import base64

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class GmailClient:

    BASE_URL = "https://gmail.googleapis.com/gmail/v1"

    def __init__(self,access_token: str):
        if not access_token:
            raise ValueError("access_token must be provided")

        self.access_token = access_token

        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Accept": "application/json"
        }

        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            headers=self.headers,
            timeout=30.0
        )

    async def _request(
            self,
            method: str,
            endpoint: str,
            params: dict | None = None,
            data: dict | None = None
    ) -> dict | list:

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
                f"Gmail API xatosi: {error.response.status_code} - "
                f"{error.response.text}"
            ) from error

        except httpx.HTTPError as error:
            raise RuntimeError(
                f"Gmail bilan aloqa xatosi: {error}"
            ) from error

    async def get_profile(self) -> dict:
        return await self._request(
            method="GET",
            endpoint="/users/me/profile"
        )

    async def get_messages(
            self,
            max_results: int = 20,
            page_token: str | None = None,
            label_ids: list[str] | None = None
    ) -> dict:

        return await self._request(
            method="GET",
            endpoint="/users/me/messages",
            params={
                "maxResults": max_results,
                "pageToken": page_token,
                "labelIds": label_ids
            }
        )

    async def get_message(
            self,
            message_id: str,
            format: str = "full"
    ) -> dict:

        if not message_id:
            raise ValueError("Email message ID mavjud emas.")

        return await self._request(
            method="GET",
            endpoint=f"/users/me/messages/{message_id}",
            params={"format": format}
        )

    async def search_messages(
            self,
            query: str,
            max_results: int = 20,
            page_token: str | None = None
    ) -> dict:

        if not query or not query.strip():
            raise ValueError("Qidiruv so'rovi bo'sh bo'lishi mumkin emas.")

        return await self._request(
            method="GET",
            endpoint="/users/me/messages",
            params={
                "q": query,
                "maxResults": max_results,
                "pageToken": page_token
            }
        )

    async def send_message(
            self,
            to: str,
            subject: str,
            body: str,
            cc: str | None = None,
            bcc: str | None = None
    ) -> dict:

        if not to or not to.strip():
            raise ValueError("Qabul qiluvchi email manzili kerak.")

        if not subject or not subject.strip():
            raise ValueError("Email mavzusi bo'sh bo'lishi mumkin emas.")

        if not body or not body.strip():
            raise ValueError("Email matni bo'sh bo'lishi mumkin emas.")

        message = MIMEText(body, "plain", "utf-8")

        message["To"] = to
        message["Subject"] = subject

        if cc:
            message["Cc"] = cc

        if bcc:
            message["Bcc"] = bcc

        raw_message = base64.urlsafe_b64encode(
            message.as_bytes()
        ).decode("utf-8")

        return await self._request(
            method="POST",
            endpoint="/users/me/messages/send",
            data={"raw": raw_message}
        )

    async def reply_message(
            self,
            message_id: str,
            body: str
    ) -> dict:

        if not message_id:
            raise ValueError("Javob beriladigan email ID kerak.")

        if not body or not body.strip():
            raise ValueError("Javob matni bo'sh bo'lishi mumkin emas.")

        original = await self.get_message(
            message_id=message_id,
            format="full"
        )

        headers = original.get("payload", {}).get("headers", [])

        header_map = {
            item["name"].lower(): item["value"]
            for item in headers
        }

        to = header_map.get("reply-to") or header_map.get("from")

        if not to:
            raise ValueError("Asl email yuboruvchisi topilmadi.")

        subject = header_map.get("subject", "")

        if not subject.lower().startswith("re:"):
            subject = f"Re: {subject}"

        original_message_id = header_map.get("message-id")

        references = header_map.get("references", "")

        if original_message_id:
            references = (
                f"{references} {original_message_id}".strip()
            )

        message = MIMEText(body, "plain", "utf-8")

        message["To"] = to
        message["Subject"] = subject

        if original_message_id:
            message["In-Reply-To"] = original_message_id

        if references:
            message["References"] = references

        raw_message = base64.urlsafe_b64encode(
            message.as_bytes()
        ).decode("utf-8")

        return await self._request(
            method="POST",
            endpoint="/users/me/messages/send",
            data={
                "raw": raw_message,
                "threadId": original["threadId"]
            }
        )

    async def delete_message(
            self,
            message_id: str
    ) -> dict:

        if not message_id:
            raise ValueError("O'chiriladigan email ID kerak.")

        return await self._request(
            method="DELETE",
            endpoint=f"/users/me/messages/{message_id}"
        )

    async def modify_message(
            self,
            message_id: str,
            add_labels: list[str] | None = None,
            remove_labels: list[str] | None = None
    ) -> dict:

        if not message_id:
            raise ValueError("Email ID mavjud emas.")

        if not add_labels and not remove_labels:
            raise ValueError("O'zgartirish uchun label ko'rsatilishi kerak.")

        return await self._request(
            method="POST",
            endpoint=f"/users/me/messages/{message_id}/modify",
            data={
                "addLabelIds": add_labels or [],
                "removeLabelIds": remove_labels or []
            }
        )

    async def close(self):
        await self.client.aclose()
