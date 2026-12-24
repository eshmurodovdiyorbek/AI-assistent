
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from backend.config.settings import settings
from backend.agents.agent_state import AgentState
from backend.services.memory_service import MemoryService


MemoryType = Literal[
    "fact",
    "preference",
    "goal",
    "project",
    "learning",
    "activity"
]


class MemoryDecision(BaseModel):

    action: Literal[
        "save",
        "update",
        "search",
        "none"
    ] = Field(
        description="Bajariladigan xotira amali"
    )

    content: str | None = Field(
        default=None,
        max_length=2000,
        description="Saqlanadigan yoki yangilanadigan xotira"
    )

    memory_type: MemoryType | None = Field(
        default=None,
        description="Xotiraning turi"
    )

    memory_id: UUID | None = Field(
        default=None,
        description="Yangilanadigan xotiraning ID raqami"
    )

    relevant_memory_ids: list[UUID] = Field(
        default_factory=list,
        description=(
            "Foydalanuvchining hozirgi xabariga "
            "tegishli mavjud xotiralarning ID raqamlari"
        )
    )


class MemoryAgent:

    def __init__(
        self,
        memory_service: MemoryService
    ):

        self.memory_service = memory_service

        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            api_key=settings.GROQ_API_TOKEN
        )

        self.memory_llm = self.llm.with_structured_output(
            MemoryDecision
        )

        self.system_prompt = """
        Sen Diyorbek AI tizimining MemoryAgent agentisan.

        Sening vazifang foydalanuvchining muhim
        ma'lumotlarini xotirada saqlash, yangilash
        va kerakli paytda topish.

        ASOSIY QOIDALAR:

        1. Har bir xabarni xotiraga saqlama.
        2. Faqat kelajakda foydalanuvchiga kerak
           bo'lishi mumkin bo'lgan muhim ma'lumotlarni saqla.
        3. Foydalanuvchining loyihalari, maqsadlari,
           afzalliklari va o'rganayotgan mavzularini saqlash mumkin.
        4. Oddiy salomlashish va umumiy savollarni saqlama.
        5. Mavjud xotirani takroran saqlama.
        6. Ma'lumot o'zgargan bo'lsa, eski xotirani yangila.
        7. Foydalanuvchi oldingi ma'lumotni so'rasa,
           tegishli xotiralarni qidir.
        8. Hozirgi suhbatga aloqador eski xotiralarni
           relevant_memory_ids ichida ko'rsat.
        9. Parol, API token va maxfiy kalitlarni saqlama.
        10. Foydalanuvchi aytmagan ma'lumotni to'qib chiqarma.

        MEMORY TYPE:

        fact - muhim faktlar
        preference - foydalanuvchi afzalliklari
        goal - maqsadlar
        project - loyihalar
        learning - o'rganayotgan mavzular
        activity - muhim faoliyatlar

        ACTION:

        save - yangi muhim xotira saqlash.
        update - mavjud xotirani yangilash.
        search - kerakli xotirani qidirish.
        none - xotira bilan bog'liq amal yo'q.

        relevant_memory_ids orqali aynan hozirgi
        xabarga aloqador mavjud xotiralarni tanla.

        Boshqa foydalanuvchining ma'lumotlaridan
        hech qachon foydalanma.
        """

    def run(
        self,
        state: AgentState
    ) -> dict:

        try:

            user_id = state["user_id"]

            messages = state.get("messages", [])

            if not messages:
                raise ValueError(
                    "Foydalanuvchi xabari mavjud emas."
                )

            current_message = messages[-1]

            if not isinstance(current_message, HumanMessage):
                raise ValueError(
                    "MemoryAgent foydalanuvchi xabarini kutmoqda."
                )

            user_text = current_message.content

            if not isinstance(user_text, str):
                raise ValueError(
                    "Faqat matnli xabarlar qo'llab-quvvatlanadi."
                )

            if not user_text.strip():
                raise ValueError(
                    "Foydalanuvchi xabari bo'sh."
                )


            memories = self.memory_service.get_all_memories(
                user_id=user_id
            )


            memories = memories[:50]

            memories_context = [
                {
                    "id": str(memory.id),
                    "content": memory.content,
                    "memory_type": memory.memory_type
                }
                for memory in memories
            ]


            analysis_prompt = f"""
            FOYDALANUVCHI XABARI:

            {user_text}

            MAVJUD XOTIRALAR:

            {memories_context}

            Vazifang:

            1. Xabar muhim yangi ma'lumotmi, aniqlagin.
            2. Mavjud ma'lumot o'zgargan bo'lsa,
               tegishli memory_id bilan update tanla.
            3. Foydalanuvchi oldingi ma'lumotni so'rasa,
               search tanla.
            4. Kerakli mavjud xotiralarni
               relevant_memory_ids ichida ko'rsat.
            5. Xotiraga aloqasi bo'lmasa none tanla.

            Bir xil ma'lumotni qayta saqlama.
            Faqat mavjud xotiralarning haqiqiy ID raqamlaridan foydalan.
            """


            decision = self.memory_llm.invoke([
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=analysis_prompt)
            ])


            memory_by_id = {
                memory.id: memory
                for memory in memories
            }

            relevant_memories = []

            for memory_id in decision.relevant_memory_ids:

                memory = memory_by_id.get(memory_id)

                if memory is not None:
                    relevant_memories.append(memory)

            memory_context = "\n".join(
                f"- {memory.content}"
                for memory in relevant_memories
            )


            if decision.action == "save":

                content = (
                    decision.content.strip()
                    if decision.content
                    else ""
                )

                if not content or not decision.memory_type:
                    raise ValueError(
                        "Saqlanadigan xotira ma'lumotlari noto'g'ri."
                    )


                normalized_content = content.casefold()

                existing_contents = {
                    memory.content.strip().casefold()
                    for memory in memories
                }

                if normalized_content in existing_contents:

                    return {
                        "agent_result": "Bu xotira avval saqlangan.",
                        "memory_context": memory_context,
                        "error": None
                    }

                memory = self.memory_service.create_memory(
                    user_id=user_id,
                    content=content,
                    memory_type=decision.memory_type
                )

                return {
                    "agent_result": (
                        f"Yangi xotira saqlandi: {memory.content}"
                    ),
                    "memory_context": memory_context,
                    "error": None
                }


            if decision.action == "update":

                if not decision.memory_id:
                    raise ValueError(
                        "Yangilanadigan xotira ID si mavjud emas."
                    )

                if decision.memory_id not in memory_by_id:
                    raise ValueError(
                        "Yangilanadigan xotira topilmadi."
                    )

                content = (
                    decision.content.strip()
                    if decision.content
                    else ""
                )

                if not content or not decision.memory_type:
                    raise ValueError(
                        "Yangilanadigan xotira ma'lumotlari noto'g'ri."
                    )

                memory = self.memory_service.update_memory(
                    memory_id=decision.memory_id,
                    user_id=user_id,
                    update_data={
                        "content": content,
                        "memory_type": decision.memory_type
                    }
                )

                return {
                    "agent_result": (
                        f"Xotira yangilandi: {memory.content}"
                    ),
                    "memory_context": memory_context,
                    "error": None
                }


            if decision.action == "search":

                if not relevant_memories:

                    return {
                        "agent_result": (
                            "So'ralgan ma'lumotga mos xotira topilmadi."
                        ),
                        "memory_context": None,
                        "error": None
                    }

                return {
                    "agent_result": (
                        "Kerakli xotiralar topildi."
                    ),
                    "memory_context": memory_context,
                    "error": None
                }


            if decision.action == "none":

                return {
                    "agent_result": None,
                    "memory_context": memory_context or None,
                    "error": None
                }

            raise ValueError(
                "MemoryAgent noma'lum qaror qaytardi."
            )

        except Exception as error:

            return {
                "agent_result": None,
                "memory_context": None,
                "error": str(error)
            }
