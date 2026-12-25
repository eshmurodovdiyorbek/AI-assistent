
from uuid import UUID

from sqlalchemy.orm import Session

from langchain_core.messages import (
    HumanMessage,
    AIMessage
)

from backend.services.conversation_service import ConversationService
from backend.services.message_service import MessageService

from backend.schemas.assistant import (
    AssistantChatRequest,
    AssistantChatResponse
)

from backend.agents.supervisor_agent import SupervisorAgent


class AssistantService:

    def __init__(
        self,
        db: Session,
        conversation_service: ConversationService,
        message_service: MessageService,
        supervisor_agent: SupervisorAgent
    ):

        self.db = db
        self.conversation_service = conversation_service
        self.message_service = message_service
        self.supervisor_agent = supervisor_agent

    async def chat(
        self,
        user_id: UUID,
        request: AssistantChatRequest
    ) -> AssistantChatResponse:


        if request.conversation_id is None:

            conversation = self.conversation_service.create_conversation(
                user_id=user_id
            )

        else:

            conversation = self.conversation_service.get_conversation(
                conversation_id=request.conversation_id,
                user_id=user_id
            )


        self.message_service.create_message(
            conversation_id=conversation.id,
            user_id=user_id,
            role="user",
            content=request.message
        )


        conversation_history = (
            self.message_service.get_messages_by_conversation(
                conversation_id=conversation.id,
                user_id=user_id
            )
        )

        messages = []

        for message in conversation_history:

            if message.role == "user":

                messages.append(
                    HumanMessage(
                        content=message.content
                    )
                )

            elif message.role == "assistant":

                messages.append(
                    AIMessage(
                        content=message.content
                    )
                )


        initial_state = {
            "user_id": user_id,
            "conversation_id": conversation.id,
            "messages": messages,

            "current_agent": None,
            "agent_plan": [],
            "agent_results": [],
            "current_agent_index": 0,

            "agent_result": None,
            "memory_context": None,
            "final_response": "",
            "error": None
        }


        result = await self.supervisor_agent.run(
            initial_state
        )

        if result.get("error"):

            raise RuntimeError(
                f"AI agentlarida xatolik: {result['error']}"
            )


        assistant_text = result.get("final_response")

        if not assistant_text:

            raise ValueError(
                "AI javob tayyorlay olmadi."
            )


        assistant_message = self.message_service.create_message(
            conversation_id=conversation.id,
            user_id=user_id,
            role="assistant",
            content=assistant_text
        )


        return AssistantChatResponse(
            conversation_id=conversation.id,
            message_id=assistant_message.id,
            message=assistant_text,
            created_at=assistant_message.created_at
        )
