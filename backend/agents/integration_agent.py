import json

from datetime import datetime, timezone
from inspect import isawaitable

from typing import Any

from langchain_groq import ChatGroq

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from backend.config.settings import settings

from backend.agents.agent_state import AgentState

from backend.schemas.integration import IntegrationDecision

from backend.services.integration_connection_service import (
    IntegrationConnectionService
)

from backend.integrations.integration_service_factory import (
    IntegrationServiceFactory
)


class IntegrationAgent:

    ALLOWED_ACTIONS = {

        "github": {
            "get_user": set(),
            "get_repositories": {
                "page", "per_page", "sort"
            },
            "get_repository": {
                "owner", "repo"
            },
            "get_issues": {
                "owner", "repo", "state", "page", "per_page"
            },
            "get_commits": {
                "owner", "repo", "sha", "page", "per_page"
            }
        },

        "gmail": {
            "get_profile": set(),
            "get_messages": {
                "max_results", "page_token", "label_ids"
            },
            "get_message": {
                "message_id", "format"
            },
            "search_messages": {
                "query", "max_results", "page_token"
            }
        },

        "google_calendar": {
            "get_calendars": set(),
            "get_events": {
                "calendar_id", "time_min", "time_max",
                "max_results", "page_token"
            },
            "get_event": {
                "event_id", "calendar_id"
            },
            "search_events": {
                "query", "calendar_id", "max_results"
            }
        },

        "instagram": {
            "get_linked_accounts": set(),
            "get_profile": {
                "instagram_user_id"
            },
            "get_media": {
                "instagram_user_id", "limit", "after"
            },
            "get_media_details": {
                "media_id"
            },
            "get_comments": {
                "media_id", "limit", "after"
            }
        },

        "linkedin": {
            "get_profile": set(),
            "get_posts": {
                "post_id"
            }
        },

        "telegram": {
            "get_bot_info": set()
        },

        "whatsapp": {
            "get_phone_number_info": set()
        },

        "youtube": {
            "search_videos": {
                "query", "max_results", "page_token"
            },
            "get_video_details": {
                "video_id"
            },
            "get_channel_details": {
                "channel_id"
            },
            "get_channel_videos": {
                "uploads_playlist_id", "max_results", "page_token"
            },
            "get_video_comments": {
                "video_id", "max_results", "page_token"
            }
        }
    }

    CONFIRMATION_ACTIONS = {
        "send_message",
        "send_template_message",
        "send_message",
        "send_email",
        "send_message",
        "reply_message",
        "delete_message",
        "modify_message",
        "create_event",
        "update_event",
        "delete_event",
        "quick_add_event",
        "create_issue",
        "create_repository",
        "create_pull_request",
        "create_posts",
        "delete_post",
        "reply_to_comment",
        "create_media_container",
        "publish_media",
        "upload_video"
    }

    def __init__(
        self,
        integration_connection_service: IntegrationConnectionService
    ):

        self.integration_connection_service = (
            integration_connection_service
        )

        self.integration_factory = IntegrationServiceFactory()

        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            api_key=settings.GROQ_API_TOKEN
        )

        self.decision_llm = self.llm.with_structured_output(
            IntegrationDecision
        )

        self.system_prompt = """
        Sen Diyorbek AI tizimining IntegrationAgent agentisan.

        Vazifang foydalanuvchining tashqi platformalar bilan
        bog'liq so'rovlarini tushunish.

        MAVJUD PLATFORMALAR VA READ-ONLY AMALLAR:

        github:
        get_user, get_repositories, get_repository,
        get_issues, get_commits.

        gmail:
        get_profile, get_messages, get_message,
        search_messages.

        google_calendar:
        get_calendars, get_events, get_event,
        search_events.

        instagram:
        get_linked_accounts, get_profile, get_media,
        get_media_details, get_comments.

        linkedin:
        get_profile, get_posts.

        telegram:
        get_bot_info.

        whatsapp:
        get_phone_number_info.

        youtube:
        search_videos, get_video_details,
        get_channel_details, get_channel_videos,
        get_video_comments.

        QOIDALAR:

        1. Foydalanuvchi so'roviga mos platformani tanla.
        2. Faqat yuqorida ko'rsatilgan read-only amallardan foydalan.
        3. Action nomini aynan ro'yxatdagidek yoz.
        4. Kerakli parametrlarni ajratib ol.
        5. Yetishmayotgan parametrlarni o'zingdan to'qib chiqarma.
        6. Agar foydalanuvchi xabar yuborish, email jo'natish,
           post yaratish yoki o'chirishni so'rasa,
           action sifatida requires_confirmation tanla.
        7. Bunday holatda parameters ichida requested_action
           va kerakli parametrlarni saqla.
        8. Platformaga ulanish talab qilinishini hisobga ol.
        """

    async def _get_decision(
        self,
        user_text: str
    ) -> IntegrationDecision:

        decision = await self.decision_llm.ainvoke([
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=user_text)
        ])

        if not isinstance(decision, IntegrationDecision):
            raise ValueError(
                "IntegrationDecision noto'g'ri formatda qaytdi."
            )

        return decision

    def _check_token_expiration(
        self,
        credentials: dict
    ) -> None:

        expires_at = credentials.get("expires_at")

        if expires_at is None:
            return

        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(
                tzinfo=timezone.utc
            )

        if expires_at <= datetime.now(timezone.utc):
            raise ValueError(
                "Platforma tokenining muddati tugagan. "
                "Platformani qayta ulang."
            )

    def _check_scopes(
        self,
        platform: str,
        action: str,
        credentials: dict
    ) -> None:

        required_scopes = {

            ("gmail", "get_profile"): {
                "https://www.googleapis.com/auth/gmail.readonly",
                "https://www.googleapis.com/auth/gmail.modify",
                "https://mail.google.com/"
            },

            ("gmail", "get_messages"): {
                "https://www.googleapis.com/auth/gmail.readonly",
                "https://www.googleapis.com/auth/gmail.modify",
                "https://mail.google.com/"
            },

            ("gmail", "get_message"): {
                "https://www.googleapis.com/auth/gmail.readonly",
                "https://www.googleapis.com/auth/gmail.modify",
                "https://mail.google.com/"
            },

            ("gmail", "search_messages"): {
                "https://www.googleapis.com/auth/gmail.readonly",
                "https://www.googleapis.com/auth/gmail.modify",
                "https://mail.google.com/"
            },

            ("google_calendar", "get_calendars"): {
                "https://www.googleapis.com/auth/calendar.readonly",
                "https://www.googleapis.com/auth/calendar"
            },

            ("google_calendar", "get_events"): {
                "https://www.googleapis.com/auth/calendar.readonly",
                "https://www.googleapis.com/auth/calendar"
            },

            ("google_calendar", "get_event"): {
                "https://www.googleapis.com/auth/calendar.readonly",
                "https://www.googleapis.com/auth/calendar"
            },

            ("google_calendar", "search_events"): {
                "https://www.googleapis.com/auth/calendar.readonly",
                "https://www.googleapis.com/auth/calendar"
            },

            ("youtube", "search_videos"): {
                "https://www.googleapis.com/auth/youtube.readonly",
                "https://www.googleapis.com/auth/youtube"
            },

            ("youtube", "get_video_details"): {
                "https://www.googleapis.com/auth/youtube.readonly",
                "https://www.googleapis.com/auth/youtube"
            },

            ("youtube", "get_channel_details"): {
                "https://www.googleapis.com/auth/youtube.readonly",
                "https://www.googleapis.com/auth/youtube"
            },

            ("instagram", "get_profile"): {
                "instagram_basic",
                "instagram_business_basic"
            },

            ("instagram", "get_media"): {
                "instagram_basic",
                "instagram_business_basic"
            },

            ("instagram", "get_linked_accounts"): {
                "instagram_basic",
                "instagram_business_basic"
            },

            ("instagram", "get_media_details"): {
                "instagram_basic",
                "instagram_business_basic"
            },

            ("instagram", "get_comments"): {
                "instagram_manage_comments"
            },

            ("linkedin", "get_profile"): {
                "openid",
                "profile",
                "r_liteprofile"
            },

            ("github", "get_user"): {
                "read:user",
                "user"
            },

            ("github", "get_repositories"): {
                "repo",
                "public_repo"
            },

            ("github", "get_repository"): {
                "repo",
                "public_repo"
            },

            ("github", "get_issues"): {
                "repo",
                "public_repo"
            },

            ("github", "get_commits"): {
                "repo",
                "public_repo"
            },

            ("whatsapp", "get_phone_number_info"): {
                "whatsapp_business_management"
            }
        }

        accepted_scopes = required_scopes.get(
            (platform, action)
        )

        if platform == "telegram":
            return

        if accepted_scopes is None:
            raise PermissionError(
                "Bu amal uchun OAuth ruxsat talabi belgilanmagan."
            )

        scopes = credentials.get("scopes") or []

        if isinstance(scopes, str):
            scopes = scopes.split()

        if not set(scopes).intersection(accepted_scopes):
            raise PermissionError(
                f"{platform} platformasida {action} "
                "uchun kerakli ruxsat mavjud emas."
            )

    async def _execute_action(
        self,
        decision: IntegrationDecision,
        user_id,
        credentials: dict
    ) -> Any:

        platform = decision.platform
        action = decision.action

        platform_actions = self.ALLOWED_ACTIONS.get(
            platform
        )

        if platform_actions is None:
            raise ValueError(
                "Platforma qo'llab-quvvatlanmaydi."
            )

        allowed_parameters = platform_actions.get(action)

        if allowed_parameters is None:
            raise ValueError(
                f"{action} hozircha bajarishga ruxsat etilmagan."
            )

        self._check_token_expiration(credentials)

        self._check_scopes(
            platform=platform,
            action=action,
            credentials=credentials
        )

        parameters = decision.parameters.copy()

        unexpected_parameters = (
            set(parameters) - allowed_parameters
        )

        if unexpected_parameters:
            raise ValueError(
                f"Ruxsat etilmagan parametrlar: "
                f"{unexpected_parameters}"
            )

        if platform == "instagram":
            parameters.setdefault(
                "instagram_user_id",
                credentials.get("account_id")
            )

        service = self.integration_factory.create(
            platform=platform,
            credentials=credentials
        )

        try:

            method = getattr(service, action)

            result = await method(**parameters)

            return result

        finally:

            close_method = getattr(
                service,
                "close",
                None
            )

            if close_method is not None:

                close_result = close_method()

                if isawaitable(close_result):
                    await close_result

    async def run(
        self,
        state: AgentState
    ) -> dict:

        try:

            messages = state.get("messages", [])

            if not messages:
                raise ValueError(
                    "Foydalanuvchi xabari mavjud emas."
                )

            current_message = messages[-1]

            if not isinstance(current_message, HumanMessage):
                raise ValueError(
                    "IntegrationAgent HumanMessage kutmoqda."
                )

            user_text = current_message.content

            if not isinstance(user_text, str) or not user_text.strip():
                raise ValueError(
                    "Foydalanuvchi xabari bo'sh."
                )

            user_id = state["user_id"]

            decision = await self._get_decision(
                user_text=user_text
            )

            if decision.action == "requires_confirmation":

                requested_action = decision.parameters.get(
                    "requested_action",
                    "noma'lum amal"
                )

                return {
                    "agent_result": (
                        f"{decision.platform} platformasida "
                        f"{requested_action} amali so'raldi. "
                        "Bu amal uchun foydalanuvchi tasdig'i kerak. "
                        "Hozircha hech qanday tashqi amal bajarilmadi."
                    ),
                    "error": None
                }

            credentials = (
                self.integration_connection_service
                .get_connection_credentials(
                    user_id=user_id,
                    platform=decision.platform
                )
            )

            if credentials is None:
                return {
                    "agent_result": (
                        f"{decision.platform} platformasi "
                        "foydalanuvchi akkauntiga ulanmagan "
                        "yoki ulanish faol emas."
                    ),
                    "error": None
                }

            result = await self._execute_action(
                decision=decision,
                user_id=user_id,
                credentials=credentials
            )

            return {
                "agent_result": json.dumps(
                    {
                        "platform": decision.platform,
                        "action": decision.action,
                        "result": result
                    },
                    ensure_ascii=False,
                    default=str
                ),
                "error": None
            }

        except Exception as error:

            return {
                "agent_result": (
                    f"Integratsiya amalini bajarishda xatolik: {error}"
                ),
                "error": str(error)
            }