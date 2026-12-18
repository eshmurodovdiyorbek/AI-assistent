import json

from typing import Any
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage , HumanMessage

from backend.config.settings import settings
from backend.agents.agent_state import AgentState
from backend.schemas.integration import IntegrationDecision


class IntegrationAgent:

    def __init__(
        self,
        integration_services: dict[str, Any]):
        self.integration_services = integration_services

        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            api_key = settings.GROQ_API_TOKEN
        )

        self.system_prompt = """
        Sen Diyorbek AI tizimining IntegrationAgent agentisan.

        Sening vazifang userning tashqi platformalar bilan
        bog'liq so'rovlarini tushunish va kerakli qarorni chiqarish.

        Qo'llab-quvvatlanadigan platformalar:
        telegram, youtube, instagram, linkedin, github,
        gmail, google_calendar, whatsapp, google_drive,
        camera, sms.

        User so'rovini tahlil qilib:
        1. Qaysi platforma kerakligini aniqlagin.
        2. Qanday amal bajarilishini aniqlagin.
        3. Kerakli parametrlarni ajratib ol.
        4. Platformaga ulanish talab qilinishini belgilagin.

        Faqat JSON formatida javob ber.
        """

    def run(self,state: AgentState):
        try:
            current_message = state["messages"][-1]

            if not isinstance(current_message, HumanMessage):
                raise ValueError(
                    "IntegrationAgent user xabarini kutmoqda."
                )

            user_text = current_message.content

            if not isinstance(user_text, str) or not user_text.strip():
                raise ValueError("User xabari bo'sh bo'lishi mumkin emas.")

            response = self.llm.invoke([
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=f"""
                           User so'rovi:
                           {user_text}
    
                           Faqat JSON formatida qaror chiqar.
                       """)
            ])

            decision_data = json.loads(response.content)

            decision = IntegrationDecision(**decision_data)

            return {
                "agent_result": decision.model_dump_json(),
                "error": None
            }

        except Exception as error:
            return {
                "agent_result": None,
                "error": str(error)
            }
