import json

from langchain_groq import ChatGroq
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage
)

from backend.agents.agent_state import AgentState
from backend.services.search_service import SearchService
from backend.config.settings import settings

class SearchAgent:

    def __init__(self, search_service: SearchService):

        self.search_service = search_service

        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            api_key=settings.GROQ_API_TOKEN
        )

        self.system_prompt = """
        Sen Diyorbek AI tizimining SearchAgent agentisan.

        Sening vazifang internetdan topilgan ma'lumotlarni
        tahlil qilish va userga tushunarli javob berish.

        QOIDALAR:

        1. Faqat berilgan qidiruv natijalariga asoslan.
        2. Ma'lumotni o'zingdan to'qib chiqarma.
        3. Bir nechta manbani solishtir.
        4. User qaysi tilda yozsa, shu tilda javob ber.
        5. Javobni aniq va tushunarli yoz.
        6. Foydalanilgan manbalarning URL manzillarini ko'rsat.
        7. Qidiruv natijalarida javob bo'lmasa, buni ochiq ayt.
        """

    def run(self, state: AgentState):

        try:

            current_message = state["messages"][-1]

            if not isinstance(current_message, HumanMessage):
                raise ValueError(
                    "SearchAgent user xabarini kutmoqda."
                )

            user_text = current_message.content

            if not isinstance(user_text, str) or not user_text.strip():
                raise ValueError(
                    "Qidiruv so'rovi bo'sh bo'lishi mumkin emas."
                )

            search_results = self.search_service.search(
                query=user_text,
                max_results=5
            )

            search_context = json.dumps(
                search_results,
                ensure_ascii=False,
                default=str
            )

            response = self.llm.invoke([
                SystemMessage(content=self.system_prompt),
                HumanMessage(
                    content=f"""
                    USER SAVOLI:
                    {user_text}

                    INTERNETDAN TOPILGAN NATIJALAR:
                    {search_context}

                    Natijalarni tahlil qil va user savoliga
                    javob ber. Foydalanilgan manbalar URL
                    manzillarini ham ko'rsat.
                    """
                )
            ])

            assistant_text = response.content

            if not isinstance(assistant_text, str):
                raise ValueError(
                    "AI javobi matn ko'rinishida emas."
                )

            return {
                "messages": [
                    AIMessage(content=assistant_text)
                ],
                "agent_result": assistant_text,
                "final_response": assistant_text,
                "error": None
            }

        except Exception as error:

            return {
                "agent_result": None,
                "error": str(error)
            }
