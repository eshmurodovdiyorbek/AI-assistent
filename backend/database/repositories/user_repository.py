from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models.user import User

class UserRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self,user_data:dict) -> User:
        user = User(**user_data)

        self.db.add(user)
        self.db.flush()

        return user

    def get_by_phone(self,phone:str) -> User | None:
        statement = select(User).where(User.phone == phone)
        result = self.db.execute(statement)
        return result.scalar_one_or_none()

    def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(User.email == email)
        result = self.db.execute(statement)
        return result.scalar_one_or_none()

    def get_by_id(self, user_id: UUID) -> User | None:
        statement = select(User).where(User.id == user_id)
        result = self.db.execute(statement)
        return result.scalar_one_or_none()

    def update(self,user: User, update_data:dict) -> User:
        allowed_fields = {
            "full_name",
            "date_of_birth",
            "phone",
            "email",
            "password_hash",
        }

        for key, value in update_data.items():
            if key in allowed_fields:
                setattr(user, key, value)

        self.db.flush()

        return user

    def delete(self,user: User):
        self.db.delete(user)
        self.db.flush()