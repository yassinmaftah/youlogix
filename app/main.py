from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db


app = FastAPI(
    title=settings.APP_NAME,
    description="Integrated Logistics Management Platform",
    version="1.0.0"
)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Welcome to YouLogiX API"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}


@app.get("/health/db")
def database_health(
    db: Session = Depends(get_db)
) -> dict[str, str]:

    db.execute(text("SELECT 1"))

    return {"database": "connected"}
