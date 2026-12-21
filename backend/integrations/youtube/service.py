from pathlib import Path

from backend.integrations.youtube.client import YouTubeClient


class YouTubeService:

    def __init__(self, client: YouTubeClient):
        self.client = client

    async def search_videos(
        self,
        query: str,
        max_results: int = 10,
        page_token: str | None = None
    ) -> dict:

        if not query or not query.strip():
            raise ValueError(
                "Video qidirish uchun mavzu kerak."
            )

        if not 1 <= max_results <= 50:
            raise ValueError(
                "Natijalar soni 1 dan 50 gacha bo'lishi kerak."
            )

        return await self.client.search_videos(
            query=query.strip(),
            max_results=max_results,
            page_token=page_token
        )

    async def get_video_details(
        self,
        video_id: str
    ) -> dict:

        if not video_id or not video_id.strip():
            raise ValueError("YouTube video ID kerak.")

        return await self.client.get_video_details(
            video_id=video_id.strip()
        )

    async def get_channel_details(
        self,
        channel_id: str
    ) -> dict:

        if not channel_id or not channel_id.strip():
            raise ValueError("YouTube channel ID kerak.")

        return await self.client.get_channel_details(
            channel_id=channel_id.strip()
        )

    async def get_channel_videos(
        self,
        uploads_playlist_id: str,
        max_results: int = 10,
        page_token: str | None = None
    ) -> dict:

        if not uploads_playlist_id or not uploads_playlist_id.strip():
            raise ValueError("Uploads playlist ID kerak.")

        if not 1 <= max_results <= 50:
            raise ValueError(
                "Videolar soni 1 dan 50 gacha bo'lishi kerak."
            )

        return await self.client.get_channel_videos(
            uploads_playlist_id=uploads_playlist_id.strip(),
            max_results=max_results,
            page_token=page_token
        )

    async def get_video_comments(
        self,
        video_id: str,
        max_results: int = 20,
        page_token: str | None = None
    ) -> dict:

        if not video_id or not video_id.strip():
            raise ValueError("YouTube video ID kerak.")

        if not 1 <= max_results <= 100:
            raise ValueError(
                "Kommentariyalar soni 1 dan 100 gacha bo'lishi kerak."
            )

        return await self.client.get_video_comments(
            video_id=video_id.strip(),
            max_results=max_results,
            page_token=page_token
        )

    async def reply_to_comment(
        self,
        parent_id: str,
        text: str
    ) -> dict:

        if not parent_id or not parent_id.strip():
            raise ValueError("Comment ID kerak.")

        if not text or not text.strip():
            raise ValueError(
                "Javob matni bo'sh bo'lishi mumkin emas."
            )

        return await self.client.reply_to_comment(
            parent_id=parent_id.strip(),
            text=text.strip()
        )

    async def upload_video(
        self,
        file_path: str,
        title: str,
        description: str = "",
        privacy_status: str = "private"
    ) -> dict:

        if not file_path or not Path(file_path).is_file():
            raise ValueError("Video fayl topilmadi.")

        if not title or not title.strip():
            raise ValueError("Video nomi kerak.")

        allowed_statuses = [
            "private",
            "public",
            "unlisted"
        ]

        if privacy_status not in allowed_statuses:
            raise ValueError(
                "Video maxfiylik holati noto'g'ri."
            )

        return await self.client.upload_video(
            file_path=file_path,
            title=title.strip(),
            description=description,
            privacy_status=privacy_status
        )

    async def close(self):
        await self.client.close()
