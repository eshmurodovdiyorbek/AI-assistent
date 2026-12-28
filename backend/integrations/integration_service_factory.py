from typing import Any

from backend.config.settings import settings

from backend.integrations.github.client import GitHubClient
from backend.integrations.github.service import GitHubService

from backend.integrations.gmail.client import GmailClient
from backend.integrations.gmail.service import GmailService

from backend.integrations.google_calendar.client import GoogleCalendarClient
from backend.integrations.google_calendar.service import GoogleCalendarService

from backend.integrations.instagram.client import InstagramClient
from backend.integrations.instagram.service import InstagramService

from backend.integrations.linkedin.client import LinkedInClient
from backend.integrations.linkedin.service import LinkedInService

from backend.integrations.telegram.client import TelegramClient
from backend.integrations.telegram.service import TelegramService

from backend.integrations.whatsapp.client import WhatsAppClient
from backend.integrations.whatsapp.service import WhatsAppService

from backend.integrations.youtube.client import YouTubeClient
from backend.integrations.youtube.service import YouTubeService


class IntegrationServiceFactory:

    @staticmethod
    def create(
        platform: str,
        credentials: dict[str, Any]
    ) -> Any:

        access_token = credentials.get("access_token")

        if not access_token:
            raise ValueError(
                f"{platform} uchun access token mavjud emas."
            )

        if platform == "github":
            client = GitHubClient(
                access_token=access_token
            )
            return GitHubService(client=client)

        if platform == "gmail":
            client = GmailClient(
                access_token=access_token
            )
            return GmailService(client=client)

        if platform == "google_calendar":
            client = GoogleCalendarClient(
                access_token=access_token
            )
            return GoogleCalendarService(client=client)

        if platform == "instagram":
            client = InstagramClient(
                access_token=access_token,
                api_version=settings.META_API_VERSION
            )
            return InstagramService(client=client)

        if platform == "linkedin":
            client = LinkedInClient(
                access_token=access_token
            )
            return LinkedInService(client=client)

        if platform == "telegram":
            client = TelegramClient(
                bot_token=access_token
            )
            return TelegramService(client=client)

        if platform == "whatsapp":
            phone_number_id = credentials.get("account_id")

            if not phone_number_id:
                raise ValueError(
                    "WhatsApp phone_number_id mavjud emas."
                )

            client = WhatsAppClient(
                access_token=access_token,
                phone_number_id=phone_number_id
            )
            return WhatsAppService(client=client)

        if platform == "youtube":
            client = YouTubeClient(
                access_token=access_token
            )
            return YouTubeService(client=client)

        raise ValueError(
            f"Qo'llab-quvvatlanmaydigan platforma: {platform}"
        )