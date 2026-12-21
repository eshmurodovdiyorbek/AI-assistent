from backend.integrations.instagram.client import InstagramClient


class InstagramService:

    def __init__(self, client: InstagramClient):
        self.client = client

    async def get_linked_accounts(self) -> dict:
        return await self.client.get_linked_accounts()

    async def get_profile(
        self,
        instagram_user_id: str
    ) -> dict:

        if not instagram_user_id or not instagram_user_id.strip():
            raise ValueError("Instagram user ID kerak.")

        return await self.client.get_profile(
            instagram_user_id=instagram_user_id
        )

    async def get_media(
        self,
        instagram_user_id: str,
        limit: int = 20,
        after: str | None = None
    ) -> dict:

        if not instagram_user_id or not instagram_user_id.strip():
            raise ValueError("Instagram user ID kerak.")

        if not 1 <= limit <= 100:
            raise ValueError("Limit 1 dan 100 gacha bo'lishi kerak.")

        return await self.client.get_media(
            instagram_user_id=instagram_user_id,
            limit=limit,
            after=after
        )

    async def get_media_details(
        self,
        media_id: str
    ) -> dict:

        if not media_id or not media_id.strip():
            raise ValueError("Media ID kerak.")

        return await self.client.get_media_details(
            media_id=media_id
        )

    async def get_comments(
        self,
        media_id: str,
        limit: int = 25,
        after: str | None = None
    ) -> dict:

        if not media_id or not media_id.strip():
            raise ValueError("Media ID kerak.")

        if not 1 <= limit <= 100:
            raise ValueError("Limit 1 dan 100 gacha bo'lishi kerak.")

        return await self.client.get_comments(
            media_id=media_id,
            limit=limit,
            after=after
        )

    async def reply_to_comment(
        self,
        comment_id: str,
        message: str
    ) -> dict:

        if not comment_id or not comment_id.strip():
            raise ValueError("Comment ID kerak.")

        if not message or not message.strip():
            raise ValueError("Javob matni bo'sh bo'lmasligi kerak.")

        return await self.client.reply_to_comment(
            comment_id=comment_id,
            message=message
        )

    async def create_media_container(
        self,
        instagram_user_id: str,
        image_url: str,
        caption: str | None = None
    ) -> dict:

        if not instagram_user_id or not instagram_user_id.strip():
            raise ValueError("Instagram user ID kerak.")

        if not image_url or not image_url.strip():
            raise ValueError("Rasm URL manzili kerak.")

        if not image_url.startswith(("https://", "http://")):
            raise ValueError("Rasm URL manzili noto'g'ri.")

        return await self.client.create_media_container(
            instagram_user_id=instagram_user_id,
            image_url=image_url,
            caption=caption
        )

    async def publish_media(
        self,
        instagram_user_id: str,
        creation_id: str
    ) -> dict:

        if not instagram_user_id or not instagram_user_id.strip():
            raise ValueError("Instagram user ID kerak.")

        if not creation_id or not creation_id.strip():
            raise ValueError("Media container ID kerak.")

        return await self.client.publish_media(
            instagram_user_id=instagram_user_id,
            creation_id=creation_id
        )

    async def close(self):
        await self.client.close()
