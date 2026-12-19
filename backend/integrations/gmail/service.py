
from backend.integrations.gmail.client import GmailClient


class GmailService:

    def __init__(self, client: GmailClient):
        self.client = client

    async def get_profile(self) -> dict:
        return await self.client.get_profile()

    async def get_messages(
        self,
        max_results: int = 20,
        page_token: str | None = None,
        label_ids: list[str] | None = None
    ) -> dict:

        if max_results < 1 or max_results > 500:
            raise ValueError("Email soni 1 dan 500 gacha bo'lishi kerak.")

        return await self.client.get_messages(
            max_results=max_results,
            page_token=page_token,
            label_ids=label_ids
        )

    async def get_message(
        self,
        message_id: str,
        format: str = "full"
    ) -> dict:

        if not message_id or not message_id.strip():
            raise ValueError("Email ID mavjud emas.")

        return await self.client.get_message(
            message_id=message_id,
            format=format
        )

    async def search_messages(
        self,
        query: str,
        max_results: int = 20,
        page_token: str | None = None
    ) -> dict:

        if not query or not query.strip():
            raise ValueError("Qidiruv so'rovi bo'sh bo'lishi mumkin emas.")

        return await self.client.search_messages(
            query=query,
            max_results=max_results,
            page_token=page_token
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

        return await self.client.send_message(
            to=to,
            subject=subject,
            body=body,
            cc=cc,
            bcc=bcc
        )

    async def reply_message(
        self,
        message_id: str,
        body: str
    ) -> dict:

        if not message_id or not message_id.strip():
            raise ValueError("Javob beriladigan email ID kerak.")

        if not body or not body.strip():
            raise ValueError("Javob matni bo'sh bo'lishi mumkin emas.")

        return await self.client.reply_message(
            message_id=message_id,
            body=body
        )

    async def delete_message(
        self,
        message_id: str
    ) -> dict:

        if not message_id or not message_id.strip():
            raise ValueError("O'chiriladigan email ID kerak.")

        return await self.client.delete_message(
            message_id=message_id
        )

    async def modify_message(
        self,
        message_id: str,
        add_labels: list[str] | None = None,
        remove_labels: list[str] | None = None
    ) -> dict:

        if not message_id or not message_id.strip():
            raise ValueError("Email ID mavjud emas.")

        if not add_labels and not remove_labels:
            raise ValueError("O'zgartirish uchun label ko'rsatilishi kerak.")

        return await self.client.modify_message(
            message_id=message_id,
            add_labels=add_labels,
            remove_labels=remove_labels
        )

    async def close(self):
        await self.client.close()
