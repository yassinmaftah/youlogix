from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.modules.parcels.repository import (
    ParcelRepository,
    StatusHistoryRepository,
)
from app.modules.parcels.service import ParcelService

from app.modules.senders.repository import SenderRepository
from app.modules.senders.dependencies import get_sender_repository

from app.modules.recipients.repository import RecipientRepository
from app.modules.recipients.dependencies import get_recipient_repository

from app.modules.drivers.repository import DriverRepository
from app.modules.drivers.dependencies import get_driver_repository

from app.modules.zones.repository import ZoneRepository
from app.modules.zones.dependencies import get_zone_repository


def get_parcel_repository(
    db: Session = Depends(get_db),
) -> ParcelRepository:

    return ParcelRepository(db)


def get_history_repository(
    db: Session = Depends(get_db),
) -> StatusHistoryRepository:

    return StatusHistoryRepository(db)


def get_parcel_service(
    repository: ParcelRepository = Depends(
        get_parcel_repository
    ),
    history_repository: StatusHistoryRepository = Depends(
        get_history_repository
    ),
    sender_repository: SenderRepository = Depends(
        get_sender_repository
    ),
    recipient_repository: RecipientRepository = Depends(
        get_recipient_repository
    ),
    driver_repository: DriverRepository = Depends(
        get_driver_repository
    ),
    zone_repository: ZoneRepository = Depends(
        get_zone_repository
    ),
    db: Session = Depends(get_db),
) -> ParcelService:

    return ParcelService(
        repository=repository,
        history_repository=history_repository,
        sender_repository=sender_repository,
        recipient_repository=recipient_repository,
        driver_repository=driver_repository,
        zone_repository=zone_repository,
        db=db,
    )
