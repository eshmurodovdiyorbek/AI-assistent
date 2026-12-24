from uuid import UUID
from typing import Literal

from pydantic import BaseModel, Field

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

from backend.config.settings import settings
from backend.agents.agent_state import AgentState
from backend.services.note_service import NoteService
from backend.schemas.note import NoteCreateRequest, NoteUpdateRequest


class NoteDecision(BaseModel):

    action: Literal[
        "create",
        "list",
        "get",
        "update",
        "delete",
    ] = Field(
        description="Foydalanuvchi bajarmoqchi bo'lgan eslatma amali"
    )

    note_id: UUID | None = Field(
        default=None,
        description="Eslatmaning ID raqami"
    )

    title: str | None = None
    content: str | None = None


class NoteAgent:

    def __init__(self, note_service: NoteService):

        self.note_service = note_service

        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            api_key=settings.GROQ_API_TOKEN
        )

        self.note_llm = self.llm.with_structured_output(
            NoteDecision
        )

    def run(self, state: AgentState):

        user_id = state["user_id"]

        try:
            notes = self.note_service.get_all_notes(
                user_id=user_id
            )

            notes_context = []

            for note in notes:
                notes_context.append(
                    {
                        "id": str(note.id),
                        "title": note.title,
                        "content": note.content,
                        "created_at": note.created_at.isoformat(),
                        "updated_at": note.updated_at.isoformat(),
                    }
                )

            system_message = SystemMessage(
                content=f"""
                Sen Diyorbek AI tizimining Note Agentisan.

                Sening vazifang foydalanuvchining eslatmalarini
                boshqarish.

                Quyidagi amallarni bajarishing mumkin:

                1. create - yangi eslatma yaratish.
                2. list - barcha eslatmalarni ko'rsatish.
                3. get - bitta eslatmani ko'rsatish.
                4. update - eslatmani yangilash.
                5. delete - eslatmani o'chirish.

                Mavjud eslatmalar:
                {notes_context}

                Qoidalar:

                - Foydalanuvchi nima xohlayotganini aniqlagin.
                - Yangi eslatma yaratmoqchi bo'lsa action = create bo'lsin.
                - Barcha eslatmalarni ko'rmoqchi bo'lsa action = list bo'lsin.
                - Bitta eslatmani ko'rmoqchi bo'lsa action = get bo'lsin.
                - Eslatmani o'zgartirmoqchi bo'lsa action = update bo'lsin.
                - Eslatmani o'chirmoqchi bo'lsa action = delete bo'lsin.
                - Mavjud eslatma bilan ishlaganda uning ID raqamini
                  mavjud eslatmalar ro'yxatidan tanlagin.
                - ID raqamini o'zingdan to'qib chiqarma.
                - Eslatma nomi va mazmunini to'g'ri ajratgin.
                - Foydalanuvchi bermagan ma'lumotlarni o'zingdan
                  qo'shib yuborma.
                """
            )

            last_message = state["messages"][-1]

            human_message = HumanMessage(
                content=last_message.content
            )

            decision = self.note_llm.invoke([
                system_message,
                human_message
            ])

            result = self.execute_action(
                decision=decision,
                user_id=user_id,
                notes=notes,
            )

            return {
                "agent_result": result,
                "error": None,
            }

        except Exception as error:

            return {
                "agent_result": "Eslatmalar bilan ishlashda xatolik yuz berdi.",
                "error": str(error),
            }

    def execute_action(
        self,
        decision: NoteDecision,
        user_id: UUID,
        notes: list,
    ):

        if decision.action == "create":

            note_data = NoteCreateRequest(
                title=decision.title,
                content=decision.content,
            )

            note = self.note_service.create_note(
                user_id=user_id,
                note_data=note_data,
            )

            return (
                f"'{note.title}' nomli eslatma "
                "muvaffaqiyatli yaratildi."
            )

        elif decision.action == "list":

            if not notes:
                return "Sizda hozircha eslatmalar mavjud emas."

            notes_list = []

            for note in notes:
                notes_list.append(
                    f"""
                    Eslatma: {note.title}
                    Mazmuni: {note.content}
                    Yaratilgan vaqt: {note.created_at}
                    """
                )

            return "\n".join(notes_list)

        elif decision.action == "get":

            if not decision.note_id:
                return "Qaysi eslatmani qidirayotganingizni aniqlay olmadim."

            note = self.note_service.get_note(
                note_id=decision.note_id,
                user_id=user_id,
            )

            return (
                f"Eslatma: {note.title}\n"
                f"Mazmuni: {note.content}\n"
                f"Yaratilgan vaqt: {note.created_at}\n"
                f"Yangilangan vaqt: {note.updated_at}"
            )

        elif decision.action == "update":

            if not decision.note_id:
                return "Qaysi eslatmani yangilash kerakligini aniqlay olmadim."

            update_fields = {
                "title": decision.title,
                "content": decision.content,
            }

            update_fields = {
                key: value
                for key, value in update_fields.items()
                if value is not None
            }

            update_data = NoteUpdateRequest(
                **update_fields
            )

            note = self.note_service.update_note(
                note_id=decision.note_id,
                user_id=user_id,
                update_data=update_data,
            )

            return (
                f"'{note.title}' nomli eslatma "
                "muvaffaqiyatli yangilandi."
            )

        elif decision.action == "delete":

            if not decision.note_id:
                return "Qaysi eslatmani o'chirish kerakligini aniqlay olmadim."

            note = self.note_service.get_note(
                note_id=decision.note_id,
                user_id=user_id,
            )

            self.note_service.delete_note(
                note_id=decision.note_id,
                user_id=user_id,
            )

            return (
                f"'{note.title}' nomli eslatma "
                "muvaffaqiyatli o'chirildi."
            )

        return "Noma'lum eslatma amali."
