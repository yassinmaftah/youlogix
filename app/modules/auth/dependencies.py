from fastapi import Depends
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import UnauthorizedError
from app.modules.auth.model import User
from app.modules.auth.repository import UserRepository
from app.modules.auth.service import AuthService
from app.modules.senders.repository import SenderRepository
from app.modules.senders.dependencies import get_sender_repository
from typing import Callable

from app.core.exceptions import ForbiddenError
from app.modules.auth.enums import UserRole
from app.modules.drivers.repository import DriverRepository
from app.modules.drivers.dependencies import get_driver_repository


bearer_scheme = HTTPBearer(
    auto_error=False,
    bearerFormat="JWT",
)


def get_user_repository(
    db: Session = Depends(get_db),
) -> UserRepository:

    return UserRepository(db)






def get_auth_service(
    repository: UserRepository = Depends(
        get_user_repository
    ),
    sender_repository: SenderRepository = Depends(
        get_sender_repository
    ),
    driver_repository: DriverRepository = Depends(
        get_driver_repository
    ),
    db: Session = Depends(get_db),
) -> AuthService:

    return AuthService(
        repository=repository,
        sender_repository=sender_repository,
        driver_repository=driver_repository,
        db=db,
    )




def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    service: AuthService = Depends(get_auth_service),
) -> User:

    if credentials is None:
        raise UnauthorizedError("Authentication required")

    return service.get_authenticated_user(
        credentials.credentials
    )

def require_roles(
    *allowed_roles: UserRole,
) -> Callable[..., User]:

    def role_checker(
        user: User = Depends(get_current_user),
    ) -> User:

        if user.role not in allowed_roles:
            raise ForbiddenError("Insufficient permissions")

        return user

    return role_checker