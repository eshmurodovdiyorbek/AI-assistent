from uuid import UUID

from sqlalchemy.orm import Session

from backend.database.repositories.note_repository import NoteRepository
from backend.schemas.note import NoteCreateRequest, NoteUpdateRequest


class NoteService:
    def __init__(
        self,
        db: Session,
        note_repository: NoteRepository
    ):
        self.db = db
        self.note_repository = note_repository

    def create_note(
        self,
        user_id: UUID,
        note_data: NoteCreateRequest
    ):
        note = self.note_repository.create(
            user_id=user_id,
            note_data=note_data.model_dump()
        )

        self.db.commit()
        self.db.refresh(note)

        return note

    def get_note(
        self,
        note_id: UUID,
        user_id: UUID
    ):
        note = self.note_repository.get_by_id(
            note_id=note_id,
            user_id=user_id
        )

        if note is None:
            raise ValueError("Note not found")

        return note

    def get_all_notes(self, user_id: UUID):
        notes = self.note_repository.get_all_by_user(
            user_id=user_id
        )

        return notes

    def update_note(
        self,
        note_id: UUID,
        user_id: UUID,
        update_data: NoteUpdateRequest
    ):
        note = self.note_repository.get_by_id(
            note_id=note_id,
            user_id=user_id
        )

        if note is None:
            raise ValueError("Note not found")

        update_fields = update_data.model_dump(
            exclude_unset=True,
            exclude_none=True
        )

        for key, value in update_fields.items():
            setattr(note, key, value)

        self.db.commit()
        self.db.refresh(note)

        return note

    def delete_note(
        self,
        note_id: UUID,
        user_id: UUID
    ) -> bool:
        note = self.note_repository.get_by_id(
            note_id=note_id,
            user_id=user_id
        )

        if note is None:
            raise ValueError("Note not found")

        self.note_repository.delete(
            note_id=note_id,
            user_id=user_id
        )

        self.db.commit()

        return True
