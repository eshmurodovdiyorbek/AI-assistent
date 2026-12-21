import httpx
from pathlib import Path

class YouTubeClient:

    BASE_URL = "https://www.googleapis.com/youtube/v3"

    def __init__(
        self,
        api_key: str | None = None,
        access_token: str | None = None
    ):

        if not api_key and not access_token:
            raise ValueError(
                "YouTube API key yoki access token kerak."
            )

        self.api_key = api_key
        self.access_token = access_token

        headers = {
            "Accept": "application/json"
        }

        if self.access_token:
            headers["Authorization"] = (
                f"Bearer {self.access_token}"
            )

        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            headers=headers,
            timeout=30.0
        )


    async def _request(
        self,
        method: str,
        endpoint: str,
        params: dict | None = None,
        data: dict | None = None
    ) -> dict:

        request_params = params.copy() if params else {}

        if self.api_key:
            request_params["key"] = self.api_key

        try:
            response = await self.client.request(
                method=method,
                url=endpoint,
                params=request_params,
                json=data
            )

            response.raise_for_status()

            if response.status_code == 204:
                return {}

            return response.json()

        except httpx.HTTPStatusError as error:
            raise RuntimeError(
                f"YouTube API xatosi: "
                f"{error.response.status_code} - "
                f"{error.response.text}"
            ) from error

        except httpx.HTTPError as error:
            raise RuntimeError(
                f"YouTube bilan aloqa xatosi: {error}"
            ) from error


    async def get_video_details(
        self,
        video_id: str
    ) -> dict:

        if not video_id or not video_id.strip():
            raise ValueError(
                "YouTube video ID mavjud emas."
            )

        return await self._request(
            method="GET",
            endpoint="/videos",
            params={
                "part": "snippet,statistics,contentDetails",
                "id": video_id
            }
        )


    async def get_channel_details(
        self,
        channel_id: str
    ) -> dict:

        if not channel_id or not channel_id.strip():
            raise ValueError(
                "YouTube channel ID mavjud emas."
            )

        return await self._request(
            method="GET",
            endpoint="/channels",
            params={
                "part": "snippet,statistics,contentDetails",
                "id": channel_id
            }
        )


    async def get_channel_videos(
        self,
        uploads_playlist_id: str,
        max_results: int = 10,
        page_token: str | None = None
    ) -> dict:

        if not uploads_playlist_id or not uploads_playlist_id.strip():
            raise ValueError(
                "Uploads playlist ID mavjud emas."
            )

        return await self._request(
            method="GET",
            endpoint="/playlistItems",
            params={
                "part": "snippet,contentDetails",
                "playlistId": uploads_playlist_id,
                "maxResults": max_results,
                "pageToken": page_token
            }
        )

    async def get_video_comments(
            self,
            video_id: str,
            max_results: int = 20,
            page_token: str | None = None
    ) -> dict:

        if not video_id or not video_id.strip():
            raise ValueError(
                "YouTube video ID mavjud emas."
            )

        try:
            return await self._request(
                method="GET",
                endpoint="/commentThreads",
                params={
                    "part": "snippet",
                    "videoId": video_id,
                    "maxResults": max_results,
                    "pageToken": page_token
                }
            )

        except RuntimeError as error:

            error_message = str(error).lower()

            if "commentsdisabled" in error_message:
                raise ValueError(
                    "Bu videoda kommentariyalar yopilgan."
                ) from error

            if "forbidden" in error_message:
                raise ValueError(
                    "Bu videoning kommentariyalarini "
                    "ko'rishga ruxsat yo'q."
                ) from error

            if "videoidnotfound" in error_message:
                raise ValueError(
                    "Bunday YouTube video mavjud emas."
                ) from error

            raise


    async def reply_to_comment(
        self,
        parent_id: str,
        text: str
    ) -> dict:

        if not parent_id or not parent_id.strip():
            raise ValueError(
                "Comment ID mavjud emas."
            )

        if not text or not text.strip():
            raise ValueError(
                "Javob matni bo'sh bo'lishi mumkin emas."
            )

        return await self._request(
            method="POST",
            endpoint="/comments",
            params={
                "part": "snippet"
            },
            data={
                "snippet": {
                    "parentId": parent_id,
                    "textOriginal": text
                }
            }
        )


    async def upload_video(
        self,
        file_path: str,
        title: str,
        description: str = "",
        privacy_status: str = "private"
    ) -> dict:

        if not file_path or not Path(file_path).is_file():
            raise ValueError(
                "Video fayl topilmadi."
            )

        if not title or not title.strip():
            raise ValueError(
                "Video nomi bo'sh bo'lishi mumkin emas."
            )

        allowed_statuses = [
            "private",
            "public",
            "unlisted"
        ]

        if privacy_status not in allowed_statuses:
            raise ValueError(
                "Video maxfiylik holati noto'g'ri."
            )

        metadata = {
            "snippet": {
                "title": title,
                "description": description
            },
            "status": {
                "privacyStatus": privacy_status
            }
        }

        upload_url = (
            "https://www.googleapis.com/upload/youtube/v3/videos"
        )

        try:
            with open(file_path, "rb") as video_file:

                response = await self.client.post(
                    upload_url,
                    params={
                        "uploadType": "multipart",
                        "part": "snippet,status"
                    },
                    data={
                        "metadata": metadata
                    },
                    files={
                        "media": video_file
                    }
                )

                response.raise_for_status()

                return response.json()

        except httpx.HTTPStatusError as error:
            raise RuntimeError(
                f"YouTube video yuklash xatosi: "
                f"{error.response.status_code} - "
                f"{error.response.text}"
            ) from error

        except httpx.HTTPError as error:
            raise RuntimeError(
                f"YouTube bilan aloqa xatosi: {error}"
            ) from error

    async def close(self):
         await self.client.aclose()