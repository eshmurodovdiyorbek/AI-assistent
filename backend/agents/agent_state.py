from typing import TypedDict,Annotated
from uuid import UUID

from langgraph.graph.message import add_messages

class AgentState(TypedDict):

    user_id: UUID
    conversation_id: UUID

    messages: Annotated[list,add_messages]

    current_agent: str | None

    agent_result: str | None

    agent_results: list[str]

    memory_context: str | None

    final_response: str

    error: str | None

    agent_plan: list[str]
    current_agent_index: int