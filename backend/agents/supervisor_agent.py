from typing import Literal
from inspect import iscoroutinefunction

from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)
from langgraph.graph import StateGraph, START, END

from backend.config.settings import settings
from backend.agents.agent_state import AgentState

from backend.agents.task_agent import TaskAgent
from backend.agents.calendar_agent import CalendarAgent
from backend.agents.note_agent import NoteAgent
from backend.agents.automation_agent import AutomationAgent
from backend.agents.notification_agent import NotificationAgent
from backend.agents.integration_agent import IntegrationAgent
from backend.agents.memory_agent import MemoryAgent
from backend.agents.search_agent import SearchAgent
from backend.agents.camera_agent import CameraAgent
from backend.agents.conversation_agent import ConversationAgent
from backend.agents.gmail_agent import GmailAgent


AgentName = Literal[
    "task",
    "calendar",
    "note",
    "automation",
    "notification",
    "integration",
    "search",
    "camera",
    "gmail"
]


class SupervisorDecision(BaseModel):

    agents: list[AgentName] = Field(
        default_factory=list,
        description=(
            "Foydalanuvchi so'rovini bajarish uchun "
            "kerakli agentlar ro'yxati va ularning tartibi"
        )
    )


class SupervisorAgent:

    def __init__(
        self,
        task_agent: TaskAgent,
        calendar_agent: CalendarAgent,
        note_agent: NoteAgent,
        automation_agent: AutomationAgent,
        notification_agent: NotificationAgent,
        integration_agent: IntegrationAgent,
        memory_agent: MemoryAgent,
        search_agent: SearchAgent,
        camera_agent: CameraAgent,
        conversation_agent: ConversationAgent,
        gmail_agent: GmailAgent
    ):


        self.agents = {
            "task": task_agent,
            "calendar": calendar_agent,
            "note": note_agent,
            "automation": automation_agent,
            "notification": notification_agent,
            "integration": integration_agent,
            "memory": memory_agent,
            "search": search_agent,
            "camera": camera_agent,
            "conversation": conversation_agent,
            "gmail":gmail_agent
        }


        self.llm = ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0,
            api_key=settings.GROQ_API_TOKEN
        )

        self.supervisor_llm = self.llm.with_structured_output(
            SupervisorDecision,
            method="json_schema"
        )


        self.system_prompt = """
        Sen Diyorbek AI tizimining SupervisorAgent agentisan.

        Sening vazifang foydalanuvchi so'rovini tahlil qilish
        va kerakli agentlarni to'g'ri tartibda tanlash.

        MAVJUD AGENTLAR:

        task:
        Foydalanuvchining vazifalarini boshqaradi.

        calendar:
        Kalendar tadbirlarini boshqaradi.

        note:
        Eslatmalarni yaratadi, ko'radi va boshqaradi.

        automation:
        Takrorlanuvchi avtomatik vazifalarni boshqaradi.

        notification:
        Bildirishnomalarni boshqaradi.

        integration:
        Tashqi platformalar bilan ishlaydi.

        search:
        Internetdan ma'lumot qidiradi.

        camera:
        Kameralarni va video oqimlarini boshqaradi.
        
        gmail: 
        Foydalanuvchining Gmail akkaunti bilan ishlaydi.
        Email xatlarini o'qiydi, qidiradi, yuboradi,
        javob beradi va boshqaradi.

        MUHIM QOIDALAR:

        1. Faqat kerakli agentlarni tanla.
        2. Bir nechta vazifa bo'lsa, tegishli agentlarni
           bajarilish tartibida tanla.
        3. Oddiy suhbat uchun hech qanday maxsus agent
           tanlash shart emas.
        4. Oldingi ma'lumotni eslash yoki foydalanuvchi
           xotirasiga oid so'rovlarni hisobga ol.
        5. Camera so'rovlarini camera agentiga yubor.
        6. Internetdan ma'lumot qidirish so'rovlarini
           search agentiga yubor.
        7. Kalendar bilan bog'liq so'rovlarni calendar
           agentiga yubor.
        8. Vazifalar bilan bog'liq so'rovlarni task
           agentiga yubor.
        9. Eslatmalar bilan bog'liq so'rovlarni note
           agentiga yubor.
        10. Tashqi platformalar bilan bog'liq so'rovlarni
            integration agentiga yubor.
        11. O'zingdan agent nomi to'qib chiqarma.
        12 Gmail, email, inbox, xat yuborish,
           xat o'qish va xat qidirish so'rovlarini
           doimo gmail agentiga yubor.
        13. Gmail bilan bog'liq so'rovlarni
            integration agentiga yuborma.

        memory va conversation agentlarini o'zing
        tanlama. Ular tizim tomonidan avtomatik
        ravishda kerakli tartibda ishga tushiriladi.

        Faqat mavjud agent nomlarini qaytar.
        """


        self.workflow = StateGraph(AgentState)

        self.workflow.add_node(
            "supervisor",
            self._supervisor_node
        )


        for agent_name, agent in self.agents.items():

            self.workflow.add_node(
                agent_name,
                self._build_agent_node(
                    agent_name=agent_name,
                    agent=agent
                )
            )


        self.workflow.add_edge(
            START,
            "supervisor"
        )


        self.route_map = {
            agent_name: agent_name
            for agent_name in self.agents
        }

        self.route_map["finish"] = END

        self.workflow.add_conditional_edges(
            "supervisor",
            self._route_to_agent,
            self.route_map
        )


        for agent_name in self.agents:

            self.workflow.add_conditional_edges(
                agent_name,
                self._route_to_agent,
                self.route_map
            )


        self.graph = self.workflow.compile()

    async def _supervisor_node(
        self,
        state: AgentState
    ) -> dict:

        messages = state.get("messages", [])

        if not messages:
            raise ValueError(
                "Supervisor foydalanuvchi xabarini topa olmadi."
            )

        last_message = messages[-1]

        if not isinstance(last_message, HumanMessage):
            raise ValueError(
                "Supervisor foydalanuvchi xabarini kutmoqda."
            )

        message_text = last_message.content

        if not isinstance(message_text, str):
            raise ValueError(
                "Hozircha faqat matnli so'rovlar qo'llab-quvvatlanadi."
            )

        decision = await self.supervisor_llm.ainvoke([
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=message_text)
        ])


        selected_agents = list(
            dict.fromkeys(decision.agents)
        )


        agent_plan = [
            "memory",
            *selected_agents,
            "conversation"
        ]

        return {
            "agent_plan": agent_plan,
            "agent_results": [],
            "current_agent": agent_plan[0],
            "current_agent_index": 0,
            "agent_result": None,
            "final_response": "",
            "memory_context": None,
            "error": None
        }

    def _build_agent_node(
        self,
        agent_name: str,
        agent
    ):


        if iscoroutinefunction(agent.run):

            async def async_node(
                state: AgentState
            ) -> dict:

                result = await agent.run(state)

                return self._prepare_agent_result(
                    agent_name=agent_name,
                    result=result,
                    state=state
                )

            return async_node


        def sync_node(
            state: AgentState
        ) -> dict:

            result = agent.run(state)

            return self._prepare_agent_result(
                agent_name=agent_name,
                result=result,
                state=state
            )

        return sync_node

    def _prepare_agent_result(
            self,
            agent_name: str,
            result: dict,
            state: AgentState
    ) -> dict:

        if not isinstance(result, dict):
            raise TypeError(
                f"{agent_name} agent noto'g'ri natija qaytardi."
            )

        agent_results = list(
            state.get("agent_results", [])
        )

        current_index = state.get(
            "current_agent_index",
            0
        )

        agent_plan = state.get(
            "agent_plan",
            []
        )

        next_index = current_index + 1

        next_agent = (
            agent_plan[next_index]
            if next_index < len(agent_plan)
            else None
        )

        if result.get("error"):
            return {
                "error": result["error"],
                "agent_results": agent_results,
                "current_agent_index": next_index,
                "current_agent": None
            }

        agent_result = result.get("agent_result")

        if (
                agent_name not in {"memory", "conversation"}
                and isinstance(agent_result, str)
                and agent_result.strip()
        ):
            agent_results.append(
                f"{agent_name}: {agent_result.strip()}"
            )

        if agent_name == "memory":

            update = {
                "agent_result": result.get("agent_result"),
                "memory_context": result.get("memory_context"),
                "error": None
            }


        elif agent_name == "conversation":

            update = {
                "messages": result.get("messages", []),
                "agent_result": result.get("agent_result"),
                "final_response": result.get("final_response"),
                "error": None
            }

        else:

            update = {
                "agent_result": agent_result,
                "error": None
            }

        update["agent_results"] = agent_results
        update["current_agent_index"] = next_index
        update["current_agent"] = next_agent

        return update

    @staticmethod
    def _route_to_agent(
        state: AgentState
    ) -> str:

        current_agent = state.get("current_agent")

        if current_agent is None:
            return "finish"

        return current_agent

    async def run(
        self,
        state: AgentState
    ) -> dict:

        try:

            result = await self.graph.ainvoke(state)

            return result

        except Exception as error:

            return {
                "agent_result": None,
                "final_response": "",
                "error": str(error)
            }
