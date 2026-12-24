from uuid import UUID
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

from backend.config.settings import settings
from backend.agents.agent_state import AgentState
from backend.services.automation_service import AutomationService


class AutomationDecision(BaseModel):

    action: Literal[
        "create",
        "list",
        "get",
        "update",
        "delete",
        "activate",
        "deactivate",
    ] = Field(
        description="Foydalanuvchi bajarmoqchi bo'lgan avtomatlashtirish amali"
    )

    automation_id: UUID | None = Field(
        default=None,
        description="Avtomatlashtirish ID raqami"
    )

    title: str | None = None
    description: str | None = None
    action_type: str | None = None
    action_data: dict | None = None
    schedule_type: Literal[
        "once",
        "daily",
        "weekly",
        "monthly",
    ] | None = None
    scheduled_at: datetime | None = None
    recurrence_interval: int | None = None


class AutomationAgent:

    def __init__(self, automation_service: AutomationService):

        self.automation_service = automation_service

        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            api_key=settings.GROQ_API_TOKEN,
        )

        self.automation_llm = self.llm.with_structured_output(
            AutomationDecision
        )

    def run(self, state: AgentState):

        user_id = state["user_id"]

        try:
            automations = self.automation_service.get_all_automations(
                user_id=user_id
            )

            automations_context = []

            for automation in automations:
                automations_context.append(
                    {
                        "id": str(automation.id),
                        "title": automation.title,
                        "description": automation.description,
                        "action_type": automation.action_type,
                        "action_data": automation.action_data,
                        "schedule_type": automation.schedule_type,
                        "scheduled_at": (
                            automation.scheduled_at.isoformat()
                            if automation.scheduled_at else None
                        ),
                        "next_run_at": (
                            automation.next_run_at.isoformat()
                            if automation.next_run_at else None
                        ),
                        "recurrence_interval": automation.recurrence_interval,
                        "is_active": automation.is_active,
                    }
                )

            system_message = SystemMessage(
                content=f"""
                Sen Diyorbek AI tizimining Automation Agentisan.

                Sening vazifang foydalanuvchining avtomatlashtirish
                amallarini boshqarish.

                Quyidagi amallarni bajarishing mumkin:

                1. create - yangi avtomatlashtirish yaratish.
                2. list - barcha avtomatlashtirishlarni ko'rsatish.
                3. get - bitta avtomatlashtirishni ko'rsatish.
                4. update - avtomatlashtirishni yangilash.
                5. delete - avtomatlashtirishni o'chirish.
                6. activate - avtomatlashtirishni faollashtirish.
                7. deactivate - avtomatlashtirishni to'xtatish.

                Mavjud avtomatlashtirishlar:
                {automations_context}

                Qoidalar:

                - Foydalanuvchi nima xohlayotganini aniqlagin.
                - Yangi avtomatlashtirish yaratmoqchi bo'lsa
                  action = create bo'lsin.
                - Barcha avtomatlashtirishlarni ko'rmoqchi bo'lsa
                  action = list bo'lsin.
                - Bitta avtomatlashtirishni ko'rmoqchi bo'lsa
                  action = get bo'lsin.
                - Ma'lumotlarini o'zgartirmoqchi bo'lsa
                  action = update bo'lsin.
                - O'chirmoqchi bo'lsa action = delete bo'lsin.
                - Faollashtirmoqchi bo'lsa action = activate bo'lsin.
                - To'xtatmoqchi bo'lsa action = deactivate bo'lsin.

                - Mavjud avtomatlashtirish bilan ishlaganda uning
                  ID raqamini ro'yxatdan tanlagin.
                - ID raqamini o'zingdan to'qib chiqarma.
                - schedule_type faqat once, daily, weekly yoki monthly
                  qiymatlaridan biri bo'lishi kerak.
                - Foydalanuvchi aytmagan ma'lumotlarni o'zingdan
                  to'qib chiqarma.
                - Sana va vaqtni foydalanuvchi aytgan ma'lumotlarga
                  asoslanib aniqlagin.
                """
            )

            last_message = state["messages"][-1]

            human_message = HumanMessage(
                content=last_message.content
            )

            decision = self.automation_llm.invoke([
                system_message,
                human_message
            ])

            result = self.execute_action(
                decision=decision,
                user_id=user_id,
                automations=automations,
            )

            return {
                "agent_result": result,
                "error": None,
            }

        except Exception as error:

            return {
                "agent_result": "Avtomatlashtirish bilan ishlashda xatolik yuz berdi.",
                "error": str(error),
            }

    def execute_action(
        self,
        decision: AutomationDecision,
        user_id: UUID,
        automations: list,
    ):

        if decision.action == "create":

            automation_data = {
                "title": decision.title,
                "description": decision.description,
                "action_type": decision.action_type,
                "action_data": decision.action_data,
                "schedule_type": decision.schedule_type,
                "scheduled_at": decision.scheduled_at,
                "recurrence_interval": decision.recurrence_interval,
            }

            automation_data = {
                key: value
                for key, value in automation_data.items()
                if value is not None
            }

            automation = self.automation_service.create_automation(
                user_id=user_id,
                automation_data=automation_data,
            )

            return (
                f"'{automation.title}' nomli avtomatlashtirish "
                "muvaffaqiyatli yaratildi."
            )

        elif decision.action == "list":

            if not automations:
                return "Sizda hozircha avtomatlashtirishlar mavjud emas."

            automations_list = []

            for automation in automations:
                status = (
                    "Faol"
                    if automation.is_active
                    else "Faol emas"
                )

                automations_list.append(
                    f"""
                    Nomi: {automation.title}
                    Tavsifi: {automation.description}
                    Amal turi: {automation.action_type}
                    Jadval turi: {automation.schedule_type}
                    Keyingi bajarilish vaqti: {automation.next_run_at}
                    Holati: {status}
                    """
                )

            return "\n".join(automations_list)

        elif decision.action == "get":

            if not decision.automation_id:
                return "Qaysi avtomatlashtirishni qidirayotganingizni aniqlay olmadim."

            automation = self.automation_service.get_automation(
                automation_id=decision.automation_id,
                user_id=user_id,
            )

            if automation is None:
                return "Bunday avtomatlashtirish topilmadi."

            return (
                f"Nomi: {automation.title}\n"
                f"Tavsifi: {automation.description}\n"
                f"Amal turi: {automation.action_type}\n"
                f"Jadval turi: {automation.schedule_type}\n"
                f"Boshlanish vaqti: {automation.scheduled_at}\n"
                f"Keyingi bajarilish vaqti: {automation.next_run_at}\n"
                f"Takrorlanish oralig'i: {automation.recurrence_interval}\n"
                f"Faol: {automation.is_active}"
            )

        elif decision.action == "update":

            if not decision.automation_id:
                return "Qaysi avtomatlashtirishni yangilash kerakligini aniqlay olmadim."

            update_data = {
                "title": decision.title,
                "description": decision.description,
                "action_type": decision.action_type,
                "action_data": decision.action_data,
                "schedule_type": decision.schedule_type,
                "scheduled_at": decision.scheduled_at,
                "recurrence_interval": decision.recurrence_interval,
            }

            update_data = {
                key: value
                for key, value in update_data.items()
                if value is not None
            }

            automation = self.automation_service.update_automation(
                automation_id=decision.automation_id,
                user_id=user_id,
                update_data=update_data,
            )

            if automation is None:
                return "Yangilanadigan avtomatlashtirish topilmadi."

            return (
                f"'{automation.title}' nomli avtomatlashtirish "
                "muvaffaqiyatli yangilandi."
            )

        elif decision.action == "activate":

            if not decision.automation_id:
                return "Qaysi avtomatlashtirishni faollashtirish kerakligini aniqlay olmadim."

            automation = self.automation_service.activate_automation(
                automation_id=decision.automation_id,
                user_id=user_id,
            )

            if automation is None:
                return "Faollashtiriladigan avtomatlashtirish topilmadi."

            return (
                f"'{automation.title}' nomli avtomatlashtirish "
                "muvaffaqiyatli faollashtirildi."
            )

        elif decision.action == "deactivate":

            if not decision.automation_id:
                return "Qaysi avtomatlashtirishni to'xtatish kerakligini aniqlay olmadim."

            automation = self.automation_service.deactivate_automation(
                automation_id=decision.automation_id,
                user_id=user_id,
            )

            if automation is None:
                return "To'xtatiladigan avtomatlashtirish topilmadi."

            return (
                f"'{automation.title}' nomli avtomatlashtirish "
                "muvaffaqiyatli to'xtatildi."
            )

        elif decision.action == "delete":

            if not decision.automation_id:
                return "Qaysi avtomatlashtirishni o'chirish kerakligini aniqlay olmadim."

            deleted = self.automation_service.delete_automation(
                automation_id=decision.automation_id,
                user_id=user_id,
            )

            if not deleted:
                return "O'chiriladigan avtomatlashtirish topilmadi."

            return "Avtomatlashtirish muvaffaqiyatli o'chirildi."

        return "Noma'lum avtomatlashtirish amali."
