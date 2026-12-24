import os

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.engine import make_url

from app.core.database import engine, SessionLocal
from app.core.security import hash_password
from app.main import app
from app.modules.auth.enums import UserRole
from app.modules.auth.model import User


@pytest.fixture(scope="session", autouse=True)
def migrate_test_db():
    url = make_url(str(engine.url))
    if (os.environ.get("TESTING") != "1" or url.database != "youlogix_test"
            or url.host != "test-db"):
        pytest.fail("Integration tests require the isolated compose.test.yml database")
    command.upgrade(Config("alembic.ini"), "head")
    yield
    engine.dispose()


@pytest.fixture
def client():
    # The previous fixture verifies the isolated database before truncating.
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE users, status_history, parcels, drivers, "
                          "senders, recipients, zones RESTART IDENTITY CASCADE"))
    with SessionLocal() as db:
        db.add(User(email="manager@example.com",
                    password_hash=hash_password("TestPassword123!"),
                    role=UserRole.GESTIONNAIRE, is_active=True))
        db.commit()
    with TestClient(app) as c:
        yield c
