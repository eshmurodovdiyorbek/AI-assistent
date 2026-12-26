
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models.user import User

from backend.database.repositories.note_repository import NoteRepository

from backend.services.note_service import NoteService

from backend.schemas.note import (
    NoteCreateRequest,
    NoteUpdateRequest,
    NoteResponse
)

from backend.config.security import get_current_user


router = APIRouter(
    prefix="/notes",
    tags=["Notes"]
)


def get_note_service(
    db: Session = Depends(get_db)
) -> NoteService:

    note_repository = NoteRepository(db)

    return NoteService(
        db=db,
        note_repository=note_repository
    )


@router.post(
    "/",
    response_model=NoteResponse,
    status_code=status.HTTP_201_CREATED
)
def create_note(
    note_data: NoteCreateRequest,
    current_user: User = Depends(get_current_user),
    note_service: NoteService = Depends(get_note_service)
):

    return note_service.create_note(
        user_id=current_user.id,
        note_data=note_data
    )


@router.get(
    "/",
    response_model=list[NoteResponse]
)
def get_all_notes(
    current_user: User = Depends(get_current_user),
    note_service: NoteService = Depends(get_note_service)
):

    return note_service.get_all_notes(
        user_id=current_user.id
    )


@router.get(
    "/{note_id}",
    response_model=NoteResponse
)
def get_note(
    note_id: UUID,
    current_user: User = Depends(get_current_user),
    note_service: NoteService = Depends(get_note_service)
):

    try:
        return note_service.get_note(
            note_id=note_id,
            user_id=current_user.id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.patch(
    "/{note_id}",
    response_model=NoteResponse
)
def update_note(
    note_id: UUID,
    update_data: NoteUpdateRequest,
    current_user: User = Depends(get_current_user),
    note_service: NoteService = Depends(get_note_service)
):

    try:
        return note_service.update_note(
            note_id=note_id,
            user_id=current_user.id,
            update_data=update_data
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.delete(
    "/{note_id}"
)
def delete_note(
    note_id: UUID,
    current_user: User = Depends(get_current_user),
    note_service: NoteService = Depends(get_note_service)
):

    try:
        note_service.delete_note(
            note_id=note_id,
            user_id=current_user.id
        )

        return {
            "message": "Note successfully deleted."
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )
