from uuid import UUID
from datetime import datetime
from typing import Literal

from pydantic import BaseModel,Field

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage , HumanMessage

from backend.config.settings import settings
from backend.agents.agent_state import AgentState
from backend.services.calendar_service import CalendarService
from backend.schemas.calendar import CalendarEventCreateRequest,CalendarEventUpdateRequest

class CalendarDecision(BaseModel):

    action: Literal[
        "create",
        "list",
        "get",
        "update",
        "delete",
        "date_range",
    ] = Field(
        description="Foydalanuvchi bajarmoqchi bo`lgan kalendar amali"
    )

    event_id: UUID | None = Field(
        default=None,
        description="Kalendar voqeasining ID raqami"
    )

    title: str | None = None

    description: str | None = None

    start_time: datetime | None = None

    end_time: datetime | None = None

    location: str | None = None

    is_all_day: bool | None = None

    range_start: datetime | None = None

    range_end: datetime | None = None

class CalendarAgent:

    def __init__(self, calendar_service: CalendarService):

        self.calendar_service = calendar_service

        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            api_key=settings.GROQ_API_TOKEN
        )
        self.calendar_llm = self.llm.with_structured_output(
            CalendarDecision
        )

    def run(self,state: AgentState):

        user_id = state["user_id"]

        try:
            events = self.calendar_service.get_all_events(
                user_id=user_id
            )

            events_context = []

            for event in events:
                events_context.append(
                    {
                        "id": str(event.id),
                        "title": event.title,
                        "description": event.description,
                        "start_time": event.start_time.isoformat(),
                        "end_time": (
                            event.end_time.isoformat()
                            if event.end_time else None
                        ),
                        "location": event.location,
                        "is_all_day": event.is_all_day,
                    }
                )
            system_message = SystemMessage(
                content=f"""
                Sen Diyorbek AI tizimining Calendar Agentisan.
    
                Sening vazifang foydalanuvchining kalendar
                voqealarini boshqarish.
    
                Quyidagi amallarni bajarishing mumkin:
    
                1. create - yangi kalendar voqeasi yaratish.
                2. list - barcha voqealarni ko'rsatish.
                3. get - bitta voqeani ko'rsatish.
                4. update - voqeani yangilash.
                5. delete - voqeani o'chirish.
                6. date_range - ma'lum vaqt oralig'idagi
                   voqealarni ko'rsatish.
    
                Mavjud kalendar voqealari:
                {events_context}
    
                Qoidalar:
    
                - Foydalanuvchi nima xohlayotganini aniqlagin.
                - Voqea nomi, tavsifi, boshlanish va tugash vaqtini
                  to'g'ri ajrat.
                - Mavjud voqeani o'zgartirishda uning ID raqamini tanla.
                - Yangi voqea yaratmoqchi bo'lsa action = create bo'lsin.
                - Barcha voqealarni ko'rmoqchi bo'lsa action = list bo'lsin.
                - Aniq bir voqeani so'rasa action = get bo'lsin.
                - Ma'lum sana oralig'idagi voqealarni so'rasa
                  action = date_range bo'lsin.
                - Voqea ma'lumotlarini o'zingdan to'qib chiqarma.
                - Sana va vaqtlarni foydalanuvchi aytgan ma'lumotlarga
                  asoslanib aniqlagin.
                """
            )
            last_message = state["messages"][-1]

            human_message = HumanMessage(
                content=last_message.content
            )

            decision = self.calendar_llm.invoke([
                system_message,
                human_message
            ])

            result = self.execute_action(
                decision=decision,
                user_id=user_id,
                events=events
            )
            return {
                "agent_result": result,
                "error": None
            }
        except Exception as error:
            return {
                "agent_result":"Kalendar bilan ishlashda xatolik yuz  berdi.",
                "error": str(error)

            }

    def execute_action(self,decision: CalendarDecision, user_id: UUID, events: list):
        if decision.action == "create":

            event_data = CalendarEventCreateRequest(
                title=decision.title,
                description=decision.description,
                start_time=decision.start_time,
                end_time=decision.end_time,
                location=decision.location,
                is_all_day=decision.is_all_day or False,
            )

            event = self.calendar_service.create_event(
                user_id=user_id,
                event_data=event_data,
            )

            return (
                f"'{event.title}' nomli kalendar voqeasi "
                "muvaffaqiyatli yaratildi."
            )

        elif decision.action == "list":

            if not events:
                return "Sizda hozircha kalendar voqealari mavjud emas."

            events_list = []

            for event in events:
                events_list.append(
                    f"""
                    Voqea: {event.title}
                    Boshlanish vaqti: {event.start_time}
                    Tugash vaqti: {event.end_time}
                    Joylashuv: {event.location}
                    """
                )

            return "\n".join(events_list)

        elif decision.action == "get":

            if not decision.event_id:
                return "Qaysi kalendar voqeasini qidirayotganingizni aniqlay olmadim."

            event = self.calendar_service.get_event(
                event_id=decision.event_id,
                user_id=user_id,
            )

            return (
                f"Voqea: {event.title}\n"
                f"Tavsifi: {event.description}\n"
                f"Boshlanish vaqti: {event.start_time}\n"
                f"Tugash vaqti: {event.end_time}\n"
                f"Joylashuv: {event.location}"
            )

        elif decision.action == "update":

            if not decision.event_id:
                return "Qaysi voqeani yangilash kerakligini aniqlay olmadim."

            update_data = CalendarEventUpdateRequest(
                **decision.model_dump(
                    exclude_unset=True,
                    exclude={
                        "action",
                        "event_id",
                        "range_start",
                        "range_end",
                    }
                )
            )

            event = self.calendar_service.update_event(
                event_id=decision.event_id,
                user_id=user_id,
                update_data=update_data,
            )

            return (
                f"'{event.title}' nomli kalendar voqeasi "
                "muvaffaqiyatli yangilandi."
            )

        elif decision.action == "delete":

            if not decision.event_id:
                return "Qaysi voqeani o'chirish kerakligini aniqlay olmadim."

            event = self.calendar_service.get_event(
                event_id=decision.event_id,
                user_id=user_id,
            )

            self.calendar_service.delete_event(
                event_id=decision.event_id,
                user_id=user_id,
            )

            return (
                f"'{event.title}' nomli kalendar voqeasi "
                "muvaffaqiyatli o'chirildi."
            )

        elif decision.action == "date_range":

            if not decision.range_start or not decision.range_end:
                return "Sana oralig'ini aniqlay olmadim."

            events = self.calendar_service.get_events_by_date_range(
                user_id=user_id,
                start_date=decision.range_start,
                end_date=decision.range_end,
            )

            if not events:
                return "Bu sana oralig'ida kalendar voqealari mavjud emas."

            events_list = []

            for event in events:
                events_list.append(
                    f"""
                    Voqea: {event.title}
                    Boshlanish vaqti: {event.start_time}
                    Tugash vaqti: {event.end_time}
                    Joylashuv: {event.location}
                    """
                )

            return "\n".join(events_list)
