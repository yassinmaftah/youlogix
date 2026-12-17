from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.service import ZoneService


def get_zone_repository(
    db: Session = Depends(get_db),
) -> ZoneRepository:

    return ZoneRepository(db)


def get_zone_service(
    repository: ZoneRepository = Depends(get_zone_repository),
    db: Session = Depends(get_db),
) -> ZoneService:

    return ZoneService(repository, db)
