import httpx


class LinkedInClient:

    BASE_URL = "https://api.linkedin.com"

    def __init__(self, access_token: str):

        if not access_token:
            raise ValueError(
                "LinkedIn access token mavjud emas."
            )

        self.access_token = access_token

        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            headers={
                "Authorization": f"Bearer {self.access_token}",
                "Accept": "application/json",
                "LinkedIn-Version": "202601",
                "X-Restli-Protocol-Version": "2.0.0"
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
                f"LinkedIn API xatosi: "
                f"{error.response.status_code} - "
                f"{error.response.text}"
            ) from error

        except httpx.HTTPError as error:
            raise RuntimeError(
                f"LinkedIn bilan aloqa xatosi: {error}"
            ) from error

    async def get_profile(self) -> dict:

        return await self._request(
            method="GET",
            endpoint="/v2/userinfo"
        )


    async def create_post(
        self,
        person_id: str,
        text: str
    ) -> dict:

        if not person_id:
            raise ValueError(
                "LinkedIn user ID mavjud emas."
            )

        if not text or not text.strip():
            raise ValueError(
                "Post matni bo'sh bo'lishi mumkin emas."
            )

        post_data = {
            "author": f"urn:li:person:{person_id}",
            "commentary": text,
            "visibility": "PUBLIC",
            "distribution": {
                "feedDistribution": "MAIN_FEED",
                "targetEntities": [],
                "thirdPartyDistributionChannels": []
            },
            "lifecycleState": "PUBLISHED",
            "isReshareDisabledByAuthor": False
        }

        return await self._request(
            method="POST",
            endpoint="/rest/posts",
            data=post_data
        )

    async def get_posts(self,post_id: str) -> dict:

        if not post_id:
            raise ValueError(
                "Linkeding post_id mavjud emas."
            )

        return await self._request(
            method="GET",
            endpoint=f"/rest/posts/{post_id}"
        )

    async def delete_post(self, post_id: str) -> dict:

        if not post_id:
            raise ValueError(
                "Linkeding post_id mavjud emas."
            )
        return await self._request(
            method="DELETE",
            endpoint=f"/rest/posts/{post_id}"
        )

    async def close(self):
        await self.client.aclose()

