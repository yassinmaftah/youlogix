from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.public.repository import PublicTrackingRepository
from app.modules.public.service import PublicTrackingService


def get_public_repository(
    db: Session = Depends(get_db),
) -> PublicTrackingRepository:
    return PublicTrackingRepository(db)


def get_public_service(
    repository: PublicTrackingRepository = Depends(get_public_repository),
) -> PublicTrackingService:
    return PublicTrackingService(repository)
