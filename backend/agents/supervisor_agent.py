from langgraph.graph import StateGraph , START,END
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage,HumanMessage

from backend.agents.agent_state import AgentState

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0
)
workflow = StateGraph(AgentState)

def supervisor_node(state: AgentState):
    last_message = state["messages"][-1]

    message_text = last_message.content
    pass

def route_to_agents(state: AgentState):
    return state["current_agent"]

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