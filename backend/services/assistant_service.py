from uuid import UUID
from sqlalchemy.orm import Session

from backend.services.conversation_service import ConversationService
from backend.services.message_service import  MessageService
from backend.schemas.assistant import AssistantChatRequest,AssistantChatResponse