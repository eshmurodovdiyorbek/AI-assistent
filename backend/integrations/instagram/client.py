
import httpx


class InstagramClient:

    BASE_URL = "https://graph.facebook.com"

    def __init__(
        self,
        access_token: str,
        api_version: str
    ):
        if not access_token:
            raise ValueError(
                "Instagram access token mavjud emas."
            )

        if not api_version:
            raise ValueError(
                "Instagram API version mavjud emas."
            )

        self.access_token = access_token
        self.api_version = api_version

        self.client = httpx.AsyncClient(
            base_url=f"{self.BASE_URL}/{self.api_version}",
            headers={
                "Authorization": f"Bearer {self.access_token}",
                "Accept": "application/json"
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
                data=data
            )

            response.raise_for_status()

            if response.status_code == 204:
                return {}

            return response.json()

        except httpx.HTTPStatusError as error:
            raise RuntimeError(
                f"Instagram API xatosi: "
                f"{error.response.status_code} - "
                f"{error.response.text}"
            ) from error

        except httpx.HTTPError as error:
            raise RuntimeError(
                f"Instagram bilan aloqa xatosi: {error}"
            ) from error

    async def get_linked_accounts(self) -> dict:
        return await self._request(
            method="GET",
            endpoint="/me/accounts",
            params={
                "fields": (
                    "id,name,"
                    "instagram_business_account"
                )
            }
        )

    async def get_profile(
        self,
        instagram_user_id: str
    ) -> dict:

        if not instagram_user_id:
            raise ValueError(
                "Instagram user ID mavjud emas."
            )

        return await self._request(
            method="GET",
            endpoint=f"/{instagram_user_id}",
            params={
                "fields": (
                    "id,username,name,"
                    "biography,profile_picture_url,"
                    "followers_count,follows_count,"
                    "media_count,website"
                )
            }
        )

    async def get_media(
        self,
        instagram_user_id: str,
        limit: int = 20,
        after: str | None = None
    ) -> dict:

        if not instagram_user_id:
            raise ValueError(
                "Instagram user ID mavjud emas."
            )

        return await self._request(
            method="GET",
            endpoint=f"/{instagram_user_id}/media",
            params={
                "fields": (
                    "id,caption,media_type,"
                    "media_url,permalink,timestamp,"
                    "like_count,comments_count"
                ),
                "limit": limit,
                "after": after
            }
        )

    async def get_media_details(
        self,
        media_id: str
    ) -> dict:

        if not media_id:
            raise ValueError(
                "Media ID mavjud emas."
            )

        return await self._request(
            method="GET",
            endpoint=f"/{media_id}",
            params={
                "fields": (
                    "id,caption,media_type,"
                    "media_url,permalink,timestamp,"
                    "like_count,comments_count"
                )
            }
        )

    async def get_comments(
        self,
        media_id: str,
        limit: int = 25,
        after: str | None = None
    ) -> dict:

        if not media_id:
            raise ValueError(
                "Media ID mavjud emas."
            )

        return await self._request(
            method="GET",
            endpoint=f"/{media_id}/comments",
            params={
                "fields": (
                    "id,text,timestamp,username"
                ),
                "limit": limit,
                "after": after
            }
        )

    async def reply_to_comment(
        self,
        comment_id: str,
        message: str
    ) -> dict:

        if not comment_id:
            raise ValueError(
                "Comment ID mavjud emas."
            )

        if not message or not message.strip():
            raise ValueError(
                "Javob matni bo'sh bo'lishi mumkin emas."
            )

        return await self._request(
            method="POST",
            endpoint=f"/{comment_id}/replies",
            data={
                "message": message
            }
        )

    async def create_media_container(
        self,
        instagram_user_id: str,
        image_url: str,
        caption: str | None = None
    ) -> dict:

        if not instagram_user_id:
            raise ValueError(
                "Instagram user ID mavjud emas."
            )

        if not image_url:
            raise ValueError(
                "Rasm URL manzili mavjud emas."
            )

        data = {
            "image_url": image_url
        }

        if caption:
            data["caption"] = caption

        return await self._request(
            method="POST",
            endpoint=f"/{instagram_user_id}/media",
            data=data
        )

    async def publish_media(
        self,
        instagram_user_id: str,
        creation_id: str
    ) -> dict:

        if not instagram_user_id:
            raise ValueError(
                "Instagram user ID mavjud emas."
            )

        if not creation_id:
            raise ValueError(
                "Media container ID mavjud emas."
            )

        return await self._request(
            method="POST",
            endpoint=f"/{instagram_user_id}/media_publish",
            data={
                "creation_id": creation_id
            }
        )

    async def close(self):
        await self.client.aclose()
