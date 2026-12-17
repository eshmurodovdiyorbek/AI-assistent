from langgraph.graph import StateGraph , START,END
from langchain_groq import ChatGroq
from pydantic import BaseModel,Field
from langchain_core.messages import SystemMessage,HumanMessage

from backend.agents.agent_state import AgentState

class SupervisorDecision(BaseModel):
    agents : list[str] = Field(
        description="Bajarilishi kerak bulgan agentlar ruyxati bajarilishi tartibda"
    )

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0
)
supervisor_llm = llm.with_structured_output(SupervisorDecision)

workflow = StateGraph(AgentState)

def supervisor_node(state: AgentState):
    last_message = state["messages"][-1]
    message_text = last_message.content
    system_message = SystemMessage(
        content="""
        Sen Diyorbek AI tizimining Supervisor agentisan.

        Sening vazifang foydalanuvchi so'rovini tahlil qilish
        va qaysi agentlar ishlashi kerakligini aniqlash.

        Mavjud agentlar:
        - task
        - calendar
        - notes
        - email
        - integration
        - memory
        - research
        - automation
        - notification
        - conversation

        Kerakli agentlarni bajarilish tartibida tanla.
        Agar user oddiy suhbat qilsa yoki umumiy savol bersa
        conversation agentni tanla.
        """
    )
    human_message = HumanMessage(
        content=message_text
    )
    decision = supervisor_llm.invoke([
        system_message,
        human_message
    ])
    agent_plan = decision.agents
    current_agent = agent_plan[0] if  agent_plan else None
    current_agent_index = 0
    return {
        "agent_plan": agent_plan,
        "current_agent": current_agent,
        "current_agent_index": current_agent_index,
    }


def route_to_agents(state: AgentState):
    current_agent =  state["current_agent"]

    if current_agent is None:
        return "finish"

    return current_agent

workflow.add_node("supervisor", supervisor_node)

workflow.add_edge(START, "supervisor")

    # workflow.add_node("supervisor", supervisor_node)
    # 
    # workflow.add_node("task_agent", task_agent_node)
    # workflow.add_node("calendar_agent", calendar_agent_node)
    # workflow.add_node("notes_agent", notes_agent_node)
    # workflow.add_node("email_agent", email_agent_node)
    # workflow.add_node("integration_agent", integration_agent_node)
    # workflow.add_node("memory_agent", memory_agent_node)
    # workflow.add_node("research_agent", research_agent_node)
    # workflow.add_node("automation_agent", automation_agent_node)
# workflow.add_conditional_edges(
#     "supervisor",
#     route_to_agent,
#     {
#         "task_agent": "task_agent",
#         "calendar_agent": "calendar_agent",
#         "notes_agent": "notes_agent"
#     }
# )