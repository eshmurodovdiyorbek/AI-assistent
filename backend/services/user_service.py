from uuid import UUID
from sqlalchemy.orm import Session

from backend.database.repositories.user_repository import UserRepository
from backend.schemas.user import UserUpdateRequest

class UserService:
    def __init__(self,db: Session,user_repository: UserRepository):
        self.db=db
        self.user_repository=user_repository

    def get_profile(self,user_id: UUID):
        user = self.user_repository.get_by_id(user_id)
        if user is None:
            raise ValueError("User not found")
        return user

    def update_profile(
            self,
            user_id: UUID,
            update_data: UserUpdateRequest
    ):
        user = self.user_repository.get_by_id(user_id)

        if user is None:
            raise ValueError("User not found")

        updated_user = self.user_repository.update(
            user,
            update_data.model_dump(exclude_unset=True)
        )

        self.db.commit()

        return updated_user

    def deactivate_account(self,user_id: UUID):
        user = self.user_repository.get_by_id(user_id)

        if user is None:
            raise ValueError("User not found")

        self.user_repository.update(
            user,
            {"is_active": False}
        )

        self.db.commit()

        return user