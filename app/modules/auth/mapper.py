from app.modules.auth.model import User
from app.modules.auth.schemas import UserResponse


def to_response(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,
        email=user.email,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at,
        sender_id=user.sender_id,
        driver_id=user.driver_id,
    )