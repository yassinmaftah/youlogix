from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.drivers.repository import DriverRepository
from app.modules.drivers.service import DriverService
from app.modules.zones.dependencies import get_zone_repository
from app.modules.zones.repository import ZoneRepository


def get_driver_repository(
    db: Session = Depends(get_db),
) -> DriverRepository:

    return DriverRepository(db)


def get_driver_service(
    repository: DriverRepository = Depends(get_driver_repository),
    zone_repository: ZoneRepository = Depends(get_zone_repository),
    db: Session = Depends(get_db),
) -> DriverService:

    return DriverService(
        repository,
        zone_repository,
        db,
    )
