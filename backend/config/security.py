from uuid import UUID

import jwt
from jwt import InvalidTokenError

from fastapi import Depends , HTTPException,status
from fastapi.security import HTTPBearer , HTTPAuthorizationCredentials

from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models.user import User
from backend.database.repositories.user_repository import UserRepository
from backend.config.settings import settings

bearer_scheme = HTTPBearer(
    auto_error = False
)

def get_current_user(
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
        db: Session = Depends(get_db)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Autenfikatsiya talab qilinadi.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise credentials_exception

    token = credentials.credentials

    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        user_id = payload.get("sub")
        token_type = payload.get("type")

        if not user_id or token_type != "access":
            raise credentials_exception

        user_id = UUID(user_id)

    except (InvalidTokenError, ValueError , TypeError):
        raise credentials_exception

    user_repository = UserRepository(db)

    user = user_repository.get_by_id(
        user_id=user_id
    )

    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Foydalanuvchi akkaunti faol emas."
        )

    return user