
from uuid import uuid4

from langchain_core.messages import HumanMessage

from backend.agents.integration_agent import IntegrationAgent
from backend.agents.agent_state import AgentState


def test_integration_agent():
    agent = IntegrationAgent()

    state = {
        "user_id": uuid4(),
        "conversation_id": uuid4(),
        "messages": [
            HumanMessage(
                content="GitHub repositorylarimni ko'rsat"
            )
        ],
        "current_agent": "integration",
        "agent_result": None,
        "final_response": "",
        "error": None,
        "agent_plan": [],
        "current_agent_index": 0
    }

    result = agent.run(state)

    assert result["error"] is None
    assert result["agent_result"] is not None
