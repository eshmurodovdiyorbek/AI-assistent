from langchain_groq import ChatGroq
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage
)

from backend.config.settings import settings
from backend.agents.agent_state import AgentState
from backend.services.conversation_service import ConversationService
from backend.services.chat_message_service import ChatMessageService


class ConversationAgent:

    def __init__(
        self,
        conversation_service: ConversationService,
        chat_message_service: ChatMessageService
    ):

        self.conversation_service = conversation_service
        self.chat_message_service = chat_message_service

        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            api_key=settings.GROQ_API_TOKEN
        )

        self.system_prompt = """
        Sen Diyorbek AI nomli shaxsiy sun'iy intellekt yordamchisisan.

        Sening vazifang user bilan tabiiy, samimiy
        va tushunarli suhbatlashish.

        Qoidalar:
        1. Userga hurmat bilan javob ber.
        2. User qaysi tilda gapirsa, shu tilda javob ber.
        3. Javoblaring aniq, tushunarli va foydali bo'lsin.
        4. Keraksiz uzun javoblar yozma.
        5. Bilmagan ma'lumotingni o'ylab topma.
        6. Oldingi suhbat kontekstidan foydalan.
        7. Task, Calendar, Notes kabi maxsus vazifalarni
           tegishli agentlar bajaradi.
        """

    def run(self, state: AgentState):

        try:

            user_id = state["user_id"]
            conversation_id = state["conversation_id"]

            # 1. Suhbat shu userga tegishli ekanini tekshiramiz
            self.conversation_service.get_conversation(
                conversation_id=conversation_id,
                user_id=user_id
            )

            current_message = state["messages"][-1]

            if not isinstance(current_message, HumanMessage):
                raise ValueError(
                    "ConversationAgent user xabarini kutmoqda."
                )

            user_text = current_message.content

            if not isinstance(user_text, str):
                raise ValueError(
                    "Hozircha faqat matnli xabarlar qo'llab-quvvatlanadi."
                )

            previous_messages = (
                self.chat_message_service.get_recent_messages(
                    conversation_id=conversation_id,
                    limit=20
                )
            )

            chat_history = []

            for message in previous_messages:

                if message.role == "user":
                    chat_history.append(
                        HumanMessage(content=message.content)
                    )

                elif message.role == "assistant":
                    chat_history.append(
                        AIMessage(content=message.content)
                    )

            self.chat_message_service.create_message(
                conversation_id=conversation_id,
                role="user",
                content=user_text
            )

            messages = [
                SystemMessage(content=self.system_prompt),
                *chat_history,
                HumanMessage(content=user_text)
            ]

            response = self.llm.invoke(messages)

            assistant_text = response.content

            if not isinstance(assistant_text, str):
                raise ValueError(
                    "AI javobi matn ko'rinishida emas."
                )

            self.chat_message_service.create_message(
                conversation_id=conversation_id,
                role="assistant",
                content=assistant_text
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
