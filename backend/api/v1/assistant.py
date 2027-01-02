from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models.user import User
from backend.config.security import get_current_user

from backend.database.repositories.task_repository import TaskRepository
from backend.database.repositories.calendar_repository import CalendarRepository
from backend.database.repositories.note_repository import NoteRepository
from backend.database.repositories.automation_repository import AutomationRepository
from backend.database.repositories.notification_repository import NotificationRepository
from backend.database.repositories.memory_repository import MemoryRepository
from backend.database.repositories.conversation_repository import ConversationRepository
from backend.database.repositories.message_repository import MessageRepository
from backend.database.repositories.camera_repository import CameraRepository
from backend.database.repositories.camera_event_repository import CameraEventRepository

from backend.services.task_service import TaskService
from backend.services.calendar_service import CalendarService
from backend.services.note_service import NoteService
from backend.services.automation_service import AutomationService
from backend.services.notification_service import NotificationService
from backend.services.memory_service import MemoryService
from backend.services.search_service import SearchService
from backend.services.conversation_service import ConversationService
from backend.services.message_service import MessageService
from backend.services.assistant_service import AssistantService
from backend.services.gmail_service import  GmailService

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
from backend.agents.supervisor_agent import SupervisorAgent
from backend.agents.gmail_agent import GmailAgent

from backend.integrations.camera.camera_manager import CameraManager
from backend.integrations.camera.service import CameraService
from backend.api.v1.camera import stream_manager,vision_analyzer

from backend.schemas.assistant import (
    AssistantChatRequest,
    AssistantChatResponse
)
from backend.database.repositories.integration_connection_repository import (
    IntegrationConnectionRepository
)

from backend.services.integration_connection_service import (
    IntegrationConnectionService
)

router = APIRouter(
    prefix="/assistant",
    tags=["Assistant"]
)

def get_assistant_service(
    db: Session = Depends(get_db)
) -> AssistantService:


    task_repository = TaskRepository(db)

    task_service = TaskService(
        db=db,
        task_repository=task_repository
    )

    task_agent = TaskAgent(
        task_service=task_service
    )

    calendar_repository = CalendarRepository(db)

    calendar_service = CalendarService(
        db=db,
        calendary_repository=calendar_repository
    )

    calendar_agent = CalendarAgent(
        calendar_service=calendar_service
    )


    note_repository = NoteRepository(db)

    note_service = NoteService(
        db=db,
        note_repository=note_repository
    )

    note_agent = NoteAgent(
        note_service=note_service
    )


    automation_repository = AutomationRepository(db)

    automation_service = AutomationService(
        db=db,
        automation_repository=automation_repository
    )

    automation_agent = AutomationAgent(
        automation_service=automation_service
    )


    notification_repository = NotificationRepository(db)

    notification_service = NotificationService(
        db=db,
        notification_repository=notification_repository
    )

    notification_agent = NotificationAgent(
        notification_service=notification_service
    )

    integration_connection_repository = (
        IntegrationConnectionRepository(db)
    )

    integration_connection_service = IntegrationConnectionService(
        db=db,
        integration_connection_repository=integration_connection_repository
    )

    integration_agent = IntegrationAgent(
        integration_connection_service=integration_connection_service
    )

    memory_repository = MemoryRepository(db)

    memory_service = MemoryService(
        db=db,
        memory_repository=memory_repository
    )

    memory_agent = MemoryAgent(
        memory_service=memory_service
    )


    search_service = SearchService()

    search_agent = SearchAgent(
        search_service=search_service
    )


    camera_repository = CameraRepository(db)

    camera_manager = CameraManager(
        camera_repository=camera_repository,
    )

    camera_event_repository = CameraEventRepository(db)

    camera_service = CameraService(
        camera_manager=camera_manager,
        stream_manager=stream_manager,
        vision_analyzer=vision_analyzer,
        camera_event_repository=camera_event_repository
    )

    camera_agent = CameraAgent(
        camera_service=camera_service
    )

    conversation_repository = ConversationRepository(db)

    conversation_service = ConversationService(
        db=db,
        conversation_repository=conversation_repository
    )

    conversation_agent = ConversationAgent(
        conversation_service=conversation_service
    )

    gmail_service = GmailService(
        integration_connection_service=integration_connection_service
    )

    gmail_agent = GmailAgent(
        gmail_service=gmail_service
    )

    supervisor_agent = SupervisorAgent(
        task_agent=task_agent,
        calendar_agent=calendar_agent,
        note_agent=note_agent,
        automation_agent=automation_agent,
        notification_agent=notification_agent,
        integration_agent=integration_agent,
        memory_agent=memory_agent,
        search_agent=search_agent,
        camera_agent=camera_agent,
        conversation_agent=conversation_agent,
        gmail_agent=gmail_agent,
    )


    message_repository = MessageRepository(db)

    message_service = MessageService(
        db=db,
        message_repository=message_repository
    )



    assistant_service = AssistantService(
        db=db,
        conversation_service=conversation_service,
        message_service=message_service,
        supervisor_agent=supervisor_agent
    )

    return assistant_service



@router.post(
    "/chat",
    response_model=AssistantChatResponse,
    status_code=status.HTTP_200_OK
)
async def assistant_chat(
    request: AssistantChatRequest,
    current_user: User = Depends(get_current_user),
    assistant_service: AssistantService = Depends(get_assistant_service)
):

    try:

        response = await assistant_service.chat(
            user_id=current_user.id,
            request=request
        )

        return response

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


    except RuntimeError as error:
        import traceback
        traceback.print_exc()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error)

        )