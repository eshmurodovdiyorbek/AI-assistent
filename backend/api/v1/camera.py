from datetime import datetime
from typing import Literal
from uuid import UUID

import cv2
import numpy as np

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status
)
from backend.integrations.camera.stream_manager import (
    StreamManager,
    DatabaseCameraLookup
)
from pydantic import BaseModel, ConfigDict, Field

from sqlalchemy.orm import Session

from backend.database.connection import get_db, SessionLocal
from backend.database.models.user import User

from backend.config.security import get_current_user

from backend.database.repositories.camera_repository import (
    CameraRepository
)

from backend.database.repositories.camera_event_repository import (
    CameraEventRepository
)

from backend.integrations.camera.camera_manager import CameraManager
from backend.integrations.camera.stream_manager import StreamManager
from backend.integrations.camera.vision_analyzer import VisionAnalyzer
from backend.integrations.camera.service import CameraService


router = APIRouter(
    prefix="/cameras",
    tags=["Cameras"]
)


CameraType = Literal["usb", "phone", "ip"]

camera_lookup = DatabaseCameraLookup()

stream_manager = StreamManager(
    camera_manager=camera_lookup
)

vision_analyzer = VisionAnalyzer()


class CameraCreateRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    name: str = Field(
        min_length=2,
        max_length=120
    )

    camera_type: CameraType


class CameraResponse(BaseModel):

    id: UUID
    user_id: UUID
    name: str
    camera_type: str
    stream_path: str
    status: str
    created_at: datetime
    updated_at: datetime


class CameraEventResponse(BaseModel):

    id: UUID
    user_id: UUID
    camera_id: UUID
    event_type: str
    description: str
    confidence: float | None
    detected_at: datetime
    metadata: dict


class StreamResponse(BaseModel):

    model_config = ConfigDict(extra="ignore")

    id: UUID
    user_id: UUID
    camera_id: UUID
    source_type: str
    stream_path: str
    status: str
    created_at: datetime
    updated_at: datetime
    error_message: str | None = None


def get_camera_service(
    db: Session = Depends(get_db)
) -> CameraService:

    camera_repository = CameraRepository(db)

    camera_manager = CameraManager(
        camera_repository=camera_repository
    )

    camera_event_repository = CameraEventRepository(db)

    return CameraService(
        camera_manager=camera_manager,
        stream_manager=stream_manager,
        vision_analyzer=vision_analyzer,
        camera_event_repository=camera_event_repository
    )


@router.post(
    "/",
    response_model=CameraResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_camera(
    request: CameraCreateRequest,
    current_user: User = Depends(get_current_user),
    camera_service: CameraService = Depends(get_camera_service),
    db: Session = Depends(get_db)
):

    try:

        camera = await camera_service.add_camera(
            user_id=current_user.id,
            name=request.name,
            camera_type=request.camera_type
        )

        db.commit()

        return camera

    except ValueError as error:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


@router.get(
    "/",
    response_model=list[CameraResponse]
)
async def get_user_cameras(
    current_user: User = Depends(get_current_user),
    camera_service: CameraService = Depends(get_camera_service)
):

    return await camera_service.get_user_cameras(
        user_id=current_user.id
    )


@router.get(
    "/events",
    response_model=list[CameraEventResponse]
)
def get_all_camera_events(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    repository = CameraEventRepository(db)

    events = repository.get_all_by_user(
        user_id=current_user.id
    )

    return [
        {
            "id": event.id,
            "user_id": event.user_id,
            "camera_id": event.camera_id,
            "event_type": event.event_type,
            "description": event.description,
            "confidence": event.confidence,
            "detected_at": event.detected_at,
            "metadata": event.event_metadata
        }
        for event in events
    ]


@router.delete(
    "/events/{event_id}",
    status_code=status.HTTP_200_OK
)
def delete_camera_event(
    event_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    repository = CameraEventRepository(db)

    deleted = repository.delete(
        event_id=event_id,
        user_id=current_user.id
    )

    if not deleted:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kamera hodisasi topilmadi."
        )

    db.commit()

    return {
        "message": "Kamera hodisasi o'chirildi."
    }


@router.get(
    "/{camera_id}",
    response_model=CameraResponse
)
async def get_camera(
    camera_id: UUID,
    current_user: User = Depends(get_current_user),
    camera_service: CameraService = Depends(get_camera_service)
):

    try:

        return await camera_service.get_camera(
            user_id=current_user.id,
            camera_id=camera_id
        )

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.delete(
    "/{camera_id}",
    status_code=status.HTTP_200_OK
)
async def delete_camera(
    camera_id: UUID,
    current_user: User = Depends(get_current_user),
    camera_service: CameraService = Depends(get_camera_service),
    db: Session = Depends(get_db)
):

    try:

        result = await camera_service.remove_camera(
            user_id=current_user.id,
            camera_id=camera_id
        )

        db.commit()

        return result

    except ValueError as error:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.post(
    "/{camera_id}/stream/start",
    response_model=StreamResponse
)
async def start_camera_stream(
    camera_id: UUID,
    current_user: User = Depends(get_current_user),
    camera_service: CameraService = Depends(get_camera_service)
):

    try:

        return await camera_service.start_stream(
            user_id=current_user.id,
            camera_id=camera_id
        )

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


@router.get(
    "/{camera_id}/stream",
    response_model=StreamResponse
)
async def get_camera_stream(
    camera_id: UUID,
    current_user: User = Depends(get_current_user),
    camera_service: CameraService = Depends(get_camera_service)
):

    try:

        return await camera_service.get_stream(
            user_id=current_user.id,
            camera_id=camera_id
        )

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.post(
    "/{camera_id}/stream/stop",
    response_model=StreamResponse
)
async def stop_camera_stream(
    camera_id: UUID,
    current_user: User = Depends(get_current_user),
    camera_service: CameraService = Depends(get_camera_service)
):

    try:

        return await camera_service.stop_stream(
            user_id=current_user.id,
            camera_id=camera_id
        )

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )


@router.post(
    "/{camera_id}/analyze",
    response_model=CameraEventResponse | None
)
async def analyze_camera_frame(
    camera_id: UUID,
    image: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    camera_service: CameraService = Depends(get_camera_service),
    db: Session = Depends(get_db)
):

    try:

        prepared_image = await camera_service.prepare_image(
            image=image
        )

        image_array = np.frombuffer(
            prepared_image["image_bytes"],
            dtype=np.uint8
        )

        frame = cv2.imdecode(
            image_array,
            cv2.IMREAD_COLOR
        )

        if frame is None:

            raise ValueError(
                "Rasmni o'qib bo'lmadi."
            )

        event = await camera_service.analyze_frame(
            user_id=current_user.id,
            camera_id=camera_id,
            frame=frame
        )

        if event is not None:
            db.commit()

        return event

    except ValueError as error:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

    finally:

        await image.close()


@router.get(
    "/{camera_id}/events",
    response_model=list[CameraEventResponse]
)
async def get_camera_events(
    camera_id: UUID,
    current_user: User = Depends(get_current_user),
    camera_service: CameraService = Depends(get_camera_service),
    db: Session = Depends(get_db)
):

    try:

        await camera_service.get_camera(
            user_id=current_user.id,
            camera_id=camera_id
        )

        repository = CameraEventRepository(db)

        events = repository.get_all_by_camera(
            camera_id=camera_id,
            user_id=current_user.id
        )

        return [
            {
                "id": event.id,
                "user_id": event.user_id,
                "camera_id": event.camera_id,
                "event_type": event.event_type,
                "description": event.description,
                "confidence": event.confidence,
                "detected_at": event.detected_at,
                "metadata": event.event_metadata
            }
            for event in events
        ]

    except ValueError as error:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )