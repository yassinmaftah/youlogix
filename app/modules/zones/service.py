import logging
from math import ceil

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.modules.zones.mapper import to_response
from app.modules.zones.model import Zone
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import (
    ZoneCreate,
    ZoneUpdate,
    ZoneResponse,
)
from app.shared.pagination import PaginatedResponse


logger = logging.getLogger(__name__)


class ZoneService:

    def __init__(
        self,
        repository: ZoneRepository,
        db: Session,
    ):
        self.repository = repository
        self.db = db

    def create(self, data: ZoneCreate) -> ZoneResponse:
        zone = Zone(**data.model_dump())

        try:
            self.repository.create(zone)
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("Zone conflicts with existing data") from exc

        self.db.refresh(zone)

        logger.info("Zone created: %s", zone.id)

        return to_response(zone)

    def get_by_id(self, zone_id: int) -> ZoneResponse:
        zone = self.repository.get_by_id(zone_id)

        if zone is None:
            raise NotFoundError("Zone not found")

        return to_response(zone)

    def get_all(
        self,
        page: int,
        size: int,
        search: str | None,
        order: str,
    ) -> PaginatedResponse[ZoneResponse]:

        zones, total = self.repository.get_all(
            offset=(page - 1) * size,
            limit=size,
            search=search,
            order=order,
        )

        return PaginatedResponse(
            items=[to_response(zone) for zone in zones],
            total=total,
            page=page,
            size=size,
            pages=ceil(total / size),
        )

    def update(
        self,
        zone_id: int,
        data: ZoneUpdate,
    ) -> ZoneResponse:

        zone = self.repository.get_by_id(zone_id)

        if zone is None:
            raise NotFoundError("Zone not found")

        for key, value in data.model_dump().items():
            setattr(zone, key, value)

        try:
            self.repository.update(zone)
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("Zone conflicts with existing data") from exc

        self.db.refresh(zone)

        logger.info("Zone updated: %s", zone_id)

        return to_response(zone)

    def delete(self, zone_id: int) -> None:
        zone = self.repository.get_by_id(zone_id)

        if zone is None:
            raise NotFoundError("Zone not found")

        try:
            self.repository.delete(zone)
            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Zone is associated with existing drivers or parcels"
            ) from exc

        logger.info("Zone deleted: %s", zone_id)
