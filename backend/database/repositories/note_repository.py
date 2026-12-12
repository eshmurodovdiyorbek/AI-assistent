from uuid import UUID
from datetime import datetime

from sqlalchemy import select , func
from sqlalchemy.orm import Session

from backend.database.models.note import Note

class NoteRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self,user_id: UUID, note_data: dict) -> Note:
        note = Note(
            user_id= user_id,
            **note_data
        )

        self.db.add(note)
        self.db.flush()
        return note

    def get_by_id(self,note_id:UUID,user_id:UUID) -> Note | None:
        statement = select(Note).where(
            Note.id == note_id,
            Note.user_id == user_id
        )
        result = self.db.execute(statement)

        return result.scalar_one_or_none()

    def get_all_by_user(self,user_id:UUID) -> list[Note]:
        statement = (select(Note)
             .where(Note.user_id == user_id)
             .order_by(Note.created_at.desc())
             )
        result = self.db.execute(statement)
        return list(result.scalars().all())

    def update(self, note_id: UUID, user_id: UUID, update_data: dict) -> Note | None:
        note = self.get_by_id(note_id,user_id)
        if note is None:
            return None

        allowed_fields = {
            "title",
            "content",
        }

        for key, value in update_data.items():
            if key in allowed_fields:
                setattr(note, key, value)
        self.db.flush()
        return note

    def delete(self,note_id:UUID,user_id: UUID) -> bool:
        note = self.get_by_id(note_id,user_id)
        if note is None:
            return False
        self.db.delete(note)
        self.db.flush()
        return True