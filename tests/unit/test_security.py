from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.core.config import settings
from app.core.security import (
    create_access_token, decode_access_token, hash_password, verify_password,
)
from app.modules.auth.enums import UserRole


def test_argon2():
    password = "TestPassword123!"
    hashed = hash_password(password)
    assert hashed.startswith("$argon2")
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrong", hashed)
    assert not verify_password(password, "invalid-hash")


def test_valid_token():
    token = create_access_token(7, UserRole.LIVREUR)
    assert decode_access_token(token) == (7, UserRole.LIVREUR)


def test_expired_token():
    token = jwt.encode(
        {"sub": "7", "role": "LIVREUR", "exp": datetime.now(UTC) - timedelta(seconds=1)},
        settings.JWT_SECRET_KEY.get_secret_value(), algorithm="HS256",
    )
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


def test_forged_token():
    token = jwt.encode(
        {"sub": "7", "role": "GESTIONNAIRE", "exp": datetime.now(UTC) + timedelta(minutes=5)},
        "different-signing-key-not-valid-123456789", algorithm="HS256",
    )
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token)


def test_user_mapper_hides_password():
    import app.core.models
    from app.modules.auth.mapper import to_response
    from app.modules.auth.model import User

    user = User(id=1, email="sender@example.com", role=UserRole.CLIENT_EXPEDITEUR,
                sender_id=1, is_active=True, created_at=datetime.now(UTC),
                password_hash="not-returned")
    result = to_response(user).model_dump()
    assert result["sender_id"] == 1
    assert "password_hash" not in result
