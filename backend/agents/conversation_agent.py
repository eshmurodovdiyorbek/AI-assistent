
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage

from backend.agents.agent_state import AgentState


class ConversationAgent:

    def __init__(self):

        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0
        )

        self.system_prompt = """
        Sen Diyorbek AI nomli shaxsiy sun'iy intellekt yordamchisisan.

        Sening asosiy vazifang user bilan tabiiy,
        samimiy va tushunarli suhbatlashish.

        Qoidalar:
        1. Userga doimo hurmat bilan javob ber.
        2. User qaysi tilda gapirsa, shu tilda javob ber.
        3. Javoblaring aniq, tushunarli va foydali bo'lsin.
        4. Keraksiz uzun javoblar yozma.
        5. Agar savolga javobni bilmasang, buni ochiq ayt.
        6. Hech qachon mavjud bo'lmagan ma'lumotni o'ylab topma.
        7. Agar user oddiy suhbat qilayotgan bo'lsa,
           unga tabiiy tarzda javob ber.

        Sen hozircha oddiy suhbat uchun javob berasan.
        Task, Calendar, Note va boshqa maxsus vazifalar
        Supervisor orqali tegishli agentlarga yuboriladi.
        """

    def run(self, state: AgentState):

        try:

            messages = state["messages"]

            response = self.llm.invoke(
                [
                    SystemMessage(
                        content=self.system_prompt
                    ),
                    *messages
                ]
            )

            return {
                "agent_result": response.content,
                "error": None
            }

        except Exception as error:

            return {
                "agent_result": None,
                "error": str(error)
            }
