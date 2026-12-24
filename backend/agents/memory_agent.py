import json
from uuid import UUID

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

from backend.config.settings import settings
from backend.agents.agent_state import AgentState
from backend.services.memory_service import MemoryService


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

        self.system_prompt = """
        Sen Diyorbek AI tizimining MemoryAgent agentisan.

        Sening vazifang user xabarlarini tahlil qilish,
        muhim ma'lumotlarni xotiraga saqlash va kerakli
        xotiralarni topish.

        ASOSIY QOIDALAR:

        1. Har bir xabarni xotiraga saqlama.
        2. Faqat kelajakda userga foydasi tegadigan
           muhim ma'lumotlarni saqla.
        3. Userning maqsadlari, loyihalari, afzalliklari,
           o'rganayotgan mavzulari va muhim faoliyatlarini
           saqlash mumkin.
        4. Oddiy salomlashish, "sen kimsan?",
           "nimalar qila olasan?" kabi savollarni saqlama.
        5. Umumiy bilimga oid oddiy savollarni saqlama.
        6. User bir mavzuni qayta-qayta so'rasa,
           kelajakda kerak bo'lishi mumkin bo'lgan
           muhim tushuntirishni saqlash mumkin.
        7. Mavjud xotira bilan bir xil ma'lumotni
           qayta saqlama. Kerak bo'lsa, eski xotirani yangila.
        8. User oldingi ma'lumotni eslashni so'rasa,
           mavjud xotiralardan qidir.
        9. User aytmagan ma'lumotni o'zingdan qo'shma.

        MEMORY TYPE qiymatlari:
        fact, preference, goal, project, learning, activity

        Faqat quyidagi JSON formatida javob ber:

        {
            "action": "save",
            "content": "Saqlanadigan muhim ma'lumot",
            "memory_type": "fact",
            "memory_id": null
        }

        Yoki yangilash uchun:

        {
            "action": "update",
            "content": "Yangilangan ma'lumot",
            "memory_type": "fact",
            "memory_id": "mavjud xotira UUID"
        }

        Yoki xotiradan qidirish uchun:

        {
            "action": "search",
            "content": "",
            "memory_type": "",
            "memory_id": null
        }

        Yoki xotiraga aloqasi bo'lmasa:

        {
            "action": "none",
            "content": "",
            "memory_type": "",
            "memory_id": null
        }

        Faqat JSON qaytar. Boshqa izoh yozma.
        """

    def run(self, state: AgentState):

        try:

            user_id = state["user_id"]

            current_message = state["messages"][-1]

            if not isinstance(current_message, HumanMessage):
                raise ValueError(
                    "MemoryAgent user xabarini kutmoqda."
                )

            user_text = current_message.content

            if not isinstance(user_text, str):
                raise ValueError(
                    "Faqat matnli xabarlar qo'llab-quvvatlanadi."
                )

            memories = self.memory_service.get_all_memories(
                user_id=user_id
            )

            memories_context = []

            for memory in memories:
                memories_context.append({
                    "id": str(memory.id),
                    "content": memory.content,
                    "memory_type": memory.memory_type
                })

            analysis_prompt = f"""
            USER XABARI:
            {user_text}

            USERNING MAVJUD XOTIRALARI:
            {json.dumps(memories_context, ensure_ascii=False)}

            Yuqoridagi ma'lumotlarni tahlil qil.

            Agar yangi muhim ma'lumot bo'lsa save qil.
            Agar mavjud xotirani yangilash kerak bo'lsa update qil.
            Agar user oldingi ma'lumotni so'rasa search qil.
            Agar xotiraga aloqasi bo'lmasa none qil.

            Faqat belgilangan JSON formatida javob ber.
            """

            response = self.llm.invoke([
                HumanMessage(content=self.system_prompt),
                HumanMessage(content=analysis_prompt)
            ])

            ai_result = response.content

            if not isinstance(ai_result, str):
                raise ValueError(
                    "MemoryAgent AI javobi matn ko'rinishida emas."
                )

            ai_result = ai_result.strip()

            if ai_result.startswith("```"):
                ai_result = ai_result.replace("```json", "", 1)
                ai_result = ai_result.replace("```", "").strip()

            decision = json.loads(ai_result)

            action = decision.get("action")


            if action == "save":

                content = decision.get("content")
                memory_type = decision.get("memory_type")

                allowed_types = [
                    "fact",
                    "preference",
                    "goal",
                    "project",
                    "learning",
                    "activity"
                ]

                if not content or memory_type not in allowed_types:
                    raise ValueError(
                        "Saqlanadigan xotira ma'lumotlari noto'g'ri."
                    )

                memory = self.memory_service.create_memory(
                    user_id=user_id,
                    content=content,
                    memory_type=memory_type
                )

                return {
                    "agent_result": (
                        f"Yangi xotira saqlandi: {memory.content}"
                    ),
                    "error": None
                }

            elif action == "update":

                content = decision.get("content")
                memory_type = decision.get("memory_type")
                memory_id = decision.get("memory_id")

                allowed_types = [
                    "fact",
                    "preference",
                    "goal",
                    "project",
                    "learning",
                    "activity"
                ]

                if not content or memory_type not in allowed_types:
                    raise ValueError(
                        "Yangilanadigan xotira ma'lumotlari noto'g'ri."
                    )

                if not memory_id:
                    raise ValueError(
                        "Yangilanadigan xotira ID si ko'rsatilmagan."
                    )

                memory = self.memory_service.update_memory(
                    memory_id=UUID(memory_id),
                    user_id=user_id,
                    update_data={
                        "content": content,
                        "memory_type": memory_type
                    }
                )

                return {
                    "agent_result": (
                        f"Xotira yangilandi: {memory.content}"
                    ),
                    "error": None
                }

            elif action == "search":

                if not memories:

                    return {
                        "agent_result": (
                            "Hozircha user haqida saqlangan "
                            "xotira mavjud emas."
                        ),
                        "error": None
                    }

                memories_text = []

                for memory in memories:

                    memories_text.append(
                        f"- {memory.content}"
                    )

                return {
                    "agent_result": (
                        "Userning saqlangan xotiralari:\n"
                        + "\n".join(memories_text)
                    ),
                    "error": None
                }

            elif action == "none":

                return {
                    "agent_result": None,
                    "error": None
                }

            else:

                raise ValueError(
                    "MemoryAgent noma'lum qaror qaytardi."
                )

        except Exception as error:

            return {
                "agent_result": None,
                "error": str(error)
            }
