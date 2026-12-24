import logging

import jwt
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)
from app.modules.auth.enums import UserRole
from app.modules.auth.mapper import to_response
from app.modules.auth.model import User
from app.modules.auth.repository import UserRepository
from app.modules.auth.schemas import (
    RegisterRequest,
    LoginRequest,
    UserResponse,
    TokenResponse,
)
from app.modules.senders.model import Sender
from app.modules.senders.repository import SenderRepository


logger = logging.getLogger(__name__)

DUMMY_PASSWORD_HASH = hash_password("not-a-real-user-password")


class AuthService:

    def __init__(
        self,
        repository: UserRepository,
        sender_repository: SenderRepository,
        db: Session,
    ):
        self.repository = repository
        self.sender_repository = sender_repository
        self.db = db

    def register(self, data: RegisterRequest) -> UserResponse:

        email = str(data.email).lower()

        if (
            self.repository.get_by_email(email)
            or self.sender_repository.get_by_email(email)
        ):
            raise ConflictError("Unable to register this email")

        sender = Sender(
            email=email,
            first_name=data.first_name,
            last_name=data.last_name,
            phone=data.phone,
            address=data.address,
        )

        password_hash = hash_password(
            data.password.get_secret_value()
        )

        try:
            self.sender_repository.create(sender)

            user = User(
                email=email,
                password_hash=password_hash,
                role=UserRole.CLIENT_EXPEDITEUR,
                sender_id=sender.id,
                is_active=True,
            )

            self.repository.create(user)
            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Unable to register this email"
            ) from exc

        self.db.refresh(user)

        logger.info("User registered: %s", user.id)

        return to_response(user)

    def login(self, data: LoginRequest) -> TokenResponse:

        email = str(data.email).lower()

        user = self.repository.get_by_email(email)

        stored_hash = (
            user.password_hash if user else DUMMY_PASSWORD_HASH
        )

        valid_password = verify_password(
            data.password.get_secret_value(),
            stored_hash,
        )

        if user is None or not valid_password or not user.is_active:
            raise UnauthorizedError("Invalid email or password")

        token = create_access_token(
            user_id=user.id,
            role=user.role,
        )

        logger.info("User authenticated: %s", user.id)

        return TokenResponse(access_token=token)

    def get_authenticated_user(self, token: str) -> User:

        try:
            user_id, role = decode_access_token(token)

        except jwt.InvalidTokenError as exc:
            raise UnauthorizedError(
                "Invalid or expired access token"
            ) from exc

        user = self.repository.get_by_id(user_id)

        if user is None or not user.is_active or user.role != role:
            raise UnauthorizedError("Invalid access token")

        return user

    def me(self, user: User) -> UserResponse:
        return to_response(user)