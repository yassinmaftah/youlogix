import logging
from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.orm import Session

import app.core.models
from app.core.config import settings
from app.core.database import get_db
from app.core.handlers import register_exception_handlers

from app.modules.auth.dependencies import get_current_user, require_roles
from app.modules.auth.enums import UserRole
from app.modules.auth.router import router as auth_router
from app.modules.senders.router import router as senders_router
from app.modules.recipients.router import router as recipients_router
from app.modules.zones.router import router as zones_router
from app.modules.drivers.router import router as drivers_router
from app.modules.parcels.router import router as parcels_router
from app.modules.chatbot.router import router as chatbot_router
from app.modules.public.router import router as public_router


app = FastAPI(
    title=settings.APP_NAME,
    description="Integrated Logistics Management Platform",
    version="1.0.0",
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

register_exception_handlers(app)


# Role-based access control
manager_only = [
    Depends(require_roles(UserRole.GESTIONNAIRE))
]


# Protected routers
app.include_router(
    senders_router,
    prefix="/api/v1",
    dependencies=manager_only,
)

app.include_router(
    recipients_router,
    prefix="/api/v1",
    dependencies=manager_only,
)

app.include_router(
    zones_router,
    prefix="/api/v1",
    dependencies=manager_only,
)

app.include_router(
    drivers_router,
    prefix="/api/v1",
    dependencies=manager_only,
)

app.include_router(
    parcels_router,
    prefix="/api/v1",
)


# Authentication and public chatbot
app.include_router(auth_router)
app.include_router(public_router)
app.include_router(chatbot_router, prefix="/api/v1")


@app.get("/", dependencies=[Depends(get_current_user)])
def root() -> dict[str, str]:
    return {"message": "Welcome to YouLogiX API"}


@app.get("/health", dependencies=[Depends(get_current_user)])
def health() -> dict[str, str]:
    return {"status": "healthy"}


@app.get("/health/db", dependencies=manager_only)
def database_health(
    db: Session = Depends(get_db),
) -> dict[str, str]:

    db.execute(text("SELECT 1"))

    return {"database": "connected"}


# Frontend demonstration interface
frontend_dir = Path(__file__).resolve().parent.parent / "frontend"

app.mount(
    "/dashboard",
    StaticFiles(directory=frontend_dir, html=True),
    name="dashboard",
)
