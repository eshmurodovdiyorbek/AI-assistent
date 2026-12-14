from uuid import UUID
from argon2 import PasswordHasher
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from backend.schemas.auth import RegisterRequest

from backend.database.repositories.user_repository import UserRepository
from backend.database.repositories.session_repository import SessionRepository

class AuthService:
    def __init__(
    self,
    db: Session,
    user_repository: UserRepository,
    session_repository: SessionRepository
    ):
        self.db = db
        self.user_repository = user_repository
        self.session_repository = session_repository
        self.password_hasher = PasswordHasher()

    def register(self,user_data:RegisterRequest):
        existing_phone = self.user_repository.get_by_phone(
            user_data.phone
        )

        if existing_phone:
            raise ValueError("This phone number is already registered")

        existing_email = self.user_repository.get_by_email(
            user_data.email
        )
        if existing_email:
            raise ValueError("This email address is already registered")

        hashed_password = self.password_hasher.hash(
            user_data.password
        )

        user_data_dict = {
            "full_name": user_data.full_name,
            "date_of_birth": user_data.date_of_birth,
            "phone": user_data.phone,
            "email": user_data.email,
            "password_hash": hashed_password,
            "phone_verified": False,
            "email_verified": False,
            "is_active": True,
        }

        try:
                new_user = self.user_repository.create(user_data_dict)
                self.db.commit()
                self.db.refresh(new_user)
                return new_user
        except IntegrityError:
            self.db.rollback()
            raise ValueError(
                "Phone number or email is already registered"
            )
        except Exception:
            self.db.rollback()
            raise
