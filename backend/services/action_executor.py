
from inspect import isawaitable
from datetime import datetime, timezone
from uuid import UUID
from typing import Any

from backend.services.pending_action_service import (
    PendingActionService
)

from backend.services.integration_connection_service import (
    IntegrationConnectionService
)

from backend.services.gmail_service import GmailService

from backend.integrations.integration_service_factory import (
    IntegrationServiceFactory
)


class ActionExecutor:

    ALLOWED_ACTIONS = {

        "gmail": {
            "send_message": {
                "to", "subject", "body", "cc", "bcc"
            },
            "reply_message": {
                "message_id", "body"
            },
            "delete_message": {
                "message_id"
            },
            "modify_message": {
                "message_id", "add_labels", "remove_labels"
            }
        },

        "youtube": {
            "reply_to_comment": {
                "parent_id", "text"
            }
        },

        "instagram": {
            "reply_to_comment": {
                "comment_id", "message"
            },
            "create_media_container": {
                "instagram_user_id", "image_url", "caption"
            },
            "publish_media": {
                "instagram_user_id", "creation_id"
            }
        },

        "linkedin": {
            "create_posts": {
                "person_id", "text"
            },
            "delete_post": {
                "post_id"
            }
        },

        "telegram": {
            "send_message": {
                "chat_id", "text"
            }
        },

        "whatsapp": {
            "send_message": {
                "to", "message"
            },
            "send_template_message": {
                "to", "template_name",
                "language_code", "components"
            }
        },

        "github": {
            "create_issue": {
                "owner", "repo", "title", "body", "labels"
            },
            "create_repository": {
                "name", "description", "private", "auto_init"
            },
            "create_pull_request": {
                "owner", "repo", "title",
                "head", "base", "body"
            }
        },

        "google_calendar": {
            "create_event": {
                "event_data", "calendar_id"
            },
            "update_event": {
                "event_id", "event_data", "calendar_id"
            },
            "delete_event": {
                "event_id", "calendar_id"
            },
            "quick_add_event": {
                "text", "calendar_id"
            }
        }
    }

    REQUIRED_SCOPES = {

        "youtube": {
            "reply_to_comment": {
                "https://www.googleapis.com/auth/youtube.force-ssl"
            }
        },

        "instagram": {
            "reply_to_comment": {
                "instagram_manage_comments"
            },
            "create_media_container": {
                "instagram_content_publish"
            },
            "publish_media": {
                "instagram_content_publish"
            }
        },

        "linkedin": {
            "create_posts": {
                "w_member_social"
            },
            "delete_post": {
                "w_member_social"
            }
        },

        "whatsapp": {
            "send_message": {
                "whatsapp_business_messaging"
            },
            "send_template_message": {
                "whatsapp_business_messaging"
            }
        },

        "github": {
            "create_issue": {
                "repo", "public_repo"
            },
            "create_repository": {
                "repo", "public_repo"
            },
            "create_pull_request": {
                "repo", "public_repo"
            }
        },

        "google_calendar": {
            "create_event": {
                "https://www.googleapis.com/auth/calendar.events",
                "https://www.googleapis.com/auth/calendar"
            },
            "update_event": {
                "https://www.googleapis.com/auth/calendar.events",
                "https://www.googleapis.com/auth/calendar"
            },
            "delete_event": {
                "https://www.googleapis.com/auth/calendar.events",
                "https://www.googleapis.com/auth/calendar"
            },
            "quick_add_event": {
                "https://www.googleapis.com/auth/calendar.events",
                "https://www.googleapis.com/auth/calendar"
            }
        }
    }

    def __init__(
        self,
        pending_action_service: PendingActionService,
        integration_connection_service: IntegrationConnectionService
    ):

        self.pending_action_service = pending_action_service

        self.integration_connection_service = (
            integration_connection_service
        )

        self.integration_factory = IntegrationServiceFactory()

        self.gmail_service = GmailService(
            integration_connection_service=integration_connection_service
        )

    def _validate_action(
        self,
        platform: str,
        action: str,
        payload: dict
    ) -> None:

        platform_actions = self.ALLOWED_ACTIONS.get(platform)

        if platform_actions is None:
            raise ValueError(
                f"{platform} platformasi qo'llab-quvvatlanmaydi."
            )

        allowed_parameters = platform_actions.get(action)

        if allowed_parameters is None:
            raise PermissionError(
                f"{platform} platformasida {action} "
                "amalini bajarishga ruxsat berilmagan."
            )

        if not isinstance(payload, dict):
            raise ValueError(
                "Amal parametrlari noto'g'ri formatda."
            )

        unexpected_parameters = (
            set(payload) - allowed_parameters
        )

        if unexpected_parameters:
            raise ValueError(
                f"Ruxsat etilmagan parametrlar: "
                f"{unexpected_parameters}"
            )

    def _get_platform_credentials(
        self,
        user_id: UUID,
        platform: str
    ) -> dict:

        credentials = (
            self.integration_connection_service
            .get_connection_credentials(
                user_id=user_id,
                platform=platform
            )
        )

        if credentials is None:
            raise ValueError(
                f"{platform} platformasi ulanmagan."
            )

        if not credentials.get("access_token"):
            raise ValueError(
                f"{platform} access token mavjud emas."
            )

        expires_at = credentials.get("expires_at")

        if expires_at is not None:

            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(
                    tzinfo=timezone.utc
                )

            if expires_at <= datetime.now(timezone.utc):
                raise ValueError(
                    f"{platform} tokenining muddati tugagan. "
                    "Platformani qayta ulash kerak."
                )

        return credentials

    def _check_scopes(
        self,
        platform: str,
        action: str,
        credentials: dict
    ) -> None:

        platform_scopes = self.REQUIRED_SCOPES.get(
            platform,
            {}
        )

        required_scopes = platform_scopes.get(action)

        if platform == "telegram":
            return

        if not required_scopes:
            raise PermissionError(
                "Bu amal uchun OAuth scope belgilanmagan."
            )

        granted_scopes = credentials.get("scopes") or []

        if isinstance(granted_scopes, str):
            granted_scopes = granted_scopes.split()

        if not set(granted_scopes).intersection(required_scopes):
            raise PermissionError(
                f"{platform} platformasida {action} uchun "
                "kerakli ruxsat mavjud emas."
            )

    async def _execute_gmail(
        self,
        user_id: UUID,
        action: str,
        payload: dict
    ) -> Any:

        method = getattr(
            self.gmail_service,
            action
        )

        return await method(
            user_id=user_id,
            **payload
        )

    async def _execute_integration(
        self,
        user_id: UUID,
        platform: str,
        action: str,
        payload: dict
    ) -> Any:

        credentials = self._get_platform_credentials(
            user_id=user_id,
            platform=platform
        )

        self._check_scopes(
            platform=platform,
            action=action,
            credentials=credentials
        )

        parameters = payload.copy()

        if platform == "instagram":
            parameters.setdefault(
                "instagram_user_id",
                credentials.get("account_id")
            )

        if platform == "linkedin":
            parameters.setdefault(
                "person_id",
                credentials.get("account_id")
            )

        service = self.integration_factory.create(
            platform=platform,
            credentials=credentials
        )

        try:

            method = getattr(
                service,
                action
            )

            return await method(**parameters)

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

    async def execute_confirmed_action(
        self,
        action_id: UUID,
        user_id: UUID,
        conversation_id: UUID
    ) -> dict:

        pending_action = (
            self.pending_action_service.claim_for_execution(
                action_id=action_id,
                user_id=user_id,
                conversation_id=conversation_id
            )
        )

        if pending_action is None:
            raise ValueError(
                "Amalni bajarib bo'lmaydi. "
                "U tasdiqlanmagan, muddati tugagan yoki "
                "allaqachon bajarilmoqda."
            )

        platform = pending_action["platform"]
        action = pending_action["action"]
        payload = pending_action["payload"]

        try:

            self._validate_action(
                platform=platform,
                action=action,
                payload=payload
            )

            if platform == "gmail":

                result = await self._execute_gmail(
                    user_id=user_id,
                    action=action,
                    payload=payload
                )

            else:

                result = await self._execute_integration(
                    user_id=user_id,
                    platform=platform,
                    action=action,
                    payload=payload
                )

            completed_action = (
                self.pending_action_service.complete_action(
                    action_id=action_id,
                    user_id=user_id
                )
            )

            return {
                "success": True,
                "action_id": str(action_id),
                "platform": platform,
                "action": action,
                "status": completed_action["status"],
                "result": result
            }

        except Exception as error:

            try:

                self.pending_action_service.fail_action(
                    action_id=action_id,
                    user_id=user_id,
                    failure_reason=str(error)
                )

            except Exception:
                pass

            raise RuntimeError(
                f"{platform} platformasida {action} "
                "amalini bajarishda xatolik yuz berdi."
            ) from error
