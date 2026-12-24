from uuid import UUID
from typing import Literal

from pydantic import BaseModel, Field

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

from backend.config.settings import settings
from backend.agents.agent_state import AgentState
from backend.services.notification_service import NotificationService


class NotificationDecision(BaseModel):

    action: Literal[
        "list",
        "get",
        "get_unread",
        "unread_count",
        "mark_as_read",
        "mark_all_as_read",
        "delete",
    ] = Field(
        description="Foydalanuvchi bajarmoqchi bo'lgan bildirishnoma amali"
    )

    notification_id: UUID | None = Field(
        default=None,
        description="Bildirishnoma ID raqami"
    )


class NotificationAgent:

    def __init__(self, notification_service: NotificationService):

        self.notification_service = notification_service

        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            api_key=settings.GROQ_API_TOKEN
        )

        self.notification_llm = self.llm.with_structured_output(
            NotificationDecision
        )

    def run(self, state: AgentState):

        user_id = state["user_id"]

        try:
            notifications = self.notification_service.get_all_notifications(
                user_id=user_id
            )

            notifications_context = []

            for notification in notifications:
                notifications_context.append(
                    {
                        "id": str(notification.id),
                        "title": notification.title,
                        "message": notification.message,
                        "notification_type": notification.notification_type,
                        "is_read": notification.is_read,
                        "created_at": notification.created_at.isoformat(),
                        "read_at": (
                            notification.read_at.isoformat()
                            if notification.read_at else None
                        ),
                    }
                )

            system_message = SystemMessage(
                content=f"""
                Sen Diyorbek AI tizimining Notification Agentisan.

                Sening vazifang foydalanuvchining bildirishnomalarini
                boshqarish.

                Quyidagi amallarni bajarishing mumkin:

                1. list - barcha bildirishnomalarni ko'rsatish.
                2. get - bitta bildirishnomani ko'rsatish.
                3. get_unread - o'qilmagan bildirishnomalarni ko'rsatish.
                4. unread_count - o'qilmagan bildirishnomalar sonini ko'rsatish.
                5. mark_as_read - bitta bildirishnomani o'qilgan deb belgilash.
                6. mark_all_as_read - barcha bildirishnomalarni o'qilgan deb belgilash.
                7. delete - bitta bildirishnomani o'chirish.

                Mavjud bildirishnomalar:
                {notifications_context}

                Qoidalar:

                - Foydalanuvchi nima xohlayotganini aniqlagin.
                - Barcha bildirishnomalarni ko'rmoqchi bo'lsa
                  action = list bo'lsin.
                - Bitta bildirishnomani ko'rmoqchi bo'lsa
                  action = get bo'lsin.
                - O'qilmagan bildirishnomalarni ko'rmoqchi bo'lsa
                  action = get_unread bo'lsin.
                - O'qilmaganlar sonini so'rasa
                  action = unread_count bo'lsin.
                - Bitta bildirishnomani o'qilgan deb belgilamoqchi bo'lsa
                  action = mark_as_read bo'lsin.
                - Hammasini o'qilgan deb belgilamoqchi bo'lsa
                  action = mark_all_as_read bo'lsin.
                - Bildirishnomani o'chirmoqchi bo'lsa
                  action = delete bo'lsin.

                - Mavjud bildirishnoma bilan ishlaganda uning
                  ID raqamini ro'yxatdan tanlagin.
                - ID raqamini o'zingdan to'qib chiqarma.
                - Foydalanuvchi aytmagan ma'lumotlarni o'zingdan
                  to'qib chiqarma.
                """
            )

            last_message = state["messages"][-1]

            human_message = HumanMessage(
                content=last_message.content
            )

            decision = self.notification_llm.invoke([
                system_message,
                human_message
            ])

            result = self.execute_action(
                decision=decision,
                user_id=user_id,
                notifications=notifications,
            )

            return {
                "agent_result": result,
                "error": None,
            }

        except Exception as error:

            return {
                "agent_result": "Bildirishnomalar bilan ishlashda xatolik yuz berdi.",
                "error": str(error),
            }

    def execute_action(
        self,
        decision: NotificationDecision,
        user_id: UUID,
        notifications: list,
    ):

        if decision.action == "list":

            if not notifications:
                return "Sizda hozircha bildirishnomalar mavjud emas."

            notifications_list = []

            for notification in notifications:

                status = (
                    "O'qilgan"
                    if notification.is_read
                    else "O'qilmagan"
                )

                notifications_list.append(
                    f"""
                    Sarlavha: {notification.title}
                    Xabar: {notification.message}
                    Turi: {notification.notification_type}
                    Holati: {status}
                    Yaratilgan vaqt: {notification.created_at}
                    """
                )

            return "\n".join(notifications_list)

        elif decision.action == "get":

            if not decision.notification_id:
                return "Qaysi bildirishnomani qidirayotganingizni aniqlay olmadim."

            notification = self.notification_service.get_notification(
                notification_id=decision.notification_id,
                user_id=user_id,
            )

            return (
                f"Sarlavha: {notification.title}\n"
                f"Xabar: {notification.message}\n"
                f"Turi: {notification.notification_type}\n"
                f"O'qilgan: {notification.is_read}\n"
                f"Yaratilgan vaqt: {notification.created_at}\n"
                f"O'qilgan vaqt: {notification.read_at}"
            )

        elif decision.action == "get_unread":

            unread_notifications = (
                self.notification_service.get_unread_notifications(
                    user_id=user_id
                )
            )

            if not unread_notifications:
                return "Sizda o'qilmagan bildirishnomalar mavjud emas."

            notifications_list = []

            for notification in unread_notifications:
                notifications_list.append(
                    f"""
                    Sarlavha: {notification.title}
                    Xabar: {notification.message}
                    Turi: {notification.notification_type}
                    Yaratilgan vaqt: {notification.created_at}
                    """
                )

            return "\n".join(notifications_list)

        elif decision.action == "unread_count":

            count = self.notification_service.get_unread_count(
                user_id=user_id
            )

            return f"Sizda {count} ta o'qilmagan bildirishnoma mavjud."

        elif decision.action == "mark_as_read":

            if not decision.notification_id:
                return "Qaysi bildirishnomani o'qilgan deb belgilash kerakligini aniqlay olmadim."

            notification = self.notification_service.mark_as_read(
                notification_id=decision.notification_id,
                user_id=user_id,
            )

            return (
                f"'{notification.title}' bildirishnomasi "
                "o'qilgan deb belgilandi."
            )

        elif decision.action == "mark_all_as_read":

            count = self.notification_service.mark_all_as_read(
                user_id=user_id
            )

            return f"{count} ta bildirishnoma o'qilgan deb belgilandi."

        elif decision.action == "delete":

            if not decision.notification_id:
                return "Qaysi bildirishnomani o'chirish kerakligini aniqlay olmadim."

            deleted = self.notification_service.delete_notification(
                notification_id=decision.notification_id,
                user_id=user_id,
            )

            if not deleted:
                return "O'chiriladigan bildirishnoma topilmadi."

            return "Bildirishnoma muvaffaqiyatli o'chirildi."

        return "Noma'lum bildirishnoma amali."
