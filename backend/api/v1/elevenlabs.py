
from fastapi import APIRouter, Depends, HTTPException, status

from backend.config.security import get_current_user
from backend.database.models.user import User

from backend.integrations.elevenlabs.elevenlabs_service import (
    ElevenLabsService
)


router = APIRouter(
    prefix="/elevenlabs",
    tags=["ElevenLabs"]
)


def get_elevenlabs_service() -> ElevenLabsService:
    return ElevenLabsService()


@router.get("/conversation-token")
async def get_conversation_token(
    current_user: User = Depends(get_current_user),
    elevenlabs_service: ElevenLabsService = Depends(
        get_elevenlabs_service
    )
):
    try:
        token = await elevenlabs_service.get_conversation_token()

        return {
            "token": token,
            "agent_id": elevenlabs_service.agent_id
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="ElevenLabs token olishda xatolik yuz berdi."
        ) from error
