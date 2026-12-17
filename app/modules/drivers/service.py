import logging
from math import ceil

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.modules.drivers.mapper import to_response
from app.modules.drivers.model import Driver
from app.modules.drivers.repository import DriverRepository
from app.modules.drivers.schemas import (
    DriverCreate,
    DriverUpdate,
    DriverResponse,
)
from app.modules.zones.repository import ZoneRepository
from app.shared.pagination import PaginatedResponse


logger = logging.getLogger(__name__)


class DriverService:

    def __init__(
        self,
        repository: DriverRepository,
        zone_repository: ZoneRepository,
        db: Session,
    ):
        self.repository = repository
        self.zone_repository = zone_repository
        self.db = db

    def create(self, data: DriverCreate) -> DriverResponse:

        if self.zone_repository.get_by_id(data.zone_id) is None:
            raise NotFoundError("Zone not found")

        driver = Driver(**data.model_dump())

        try:
            self.repository.create(driver)
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("Driver conflicts with existing data") from exc

        self.db.refresh(driver)

        logger.info("Driver created: %s", driver.id)

        return to_response(driver)

    def get_by_id(self, driver_id: int) -> DriverResponse:
        driver = self.repository.get_by_id(driver_id)

        if driver is None:
            raise NotFoundError("Driver not found")

        return to_response(driver)

    def get_all(
        self,
        page: int,
        size: int,
        search: str | None,
        order: str,
        zone_id: int | None,
    ) -> PaginatedResponse[DriverResponse]:

        drivers, total = self.repository.get_all(
            offset=(page - 1) * size,
            limit=size,
            search=search,
            order=order,
            zone_id=zone_id,
        )

        return PaginatedResponse(
            items=[to_response(driver) for driver in drivers],
            total=total,
            page=page,
            size=size,
            pages=ceil(total / size),
        )

    def update(
        self,
        driver_id: int,
        data: DriverUpdate,
    ) -> DriverResponse:

        driver = self.repository.get_by_id(driver_id)

        if driver is None:
            raise NotFoundError("Driver not found")

        if self.zone_repository.get_by_id(data.zone_id) is None:
            raise NotFoundError("Zone not found")

        for key, value in data.model_dump().items():
            setattr(driver, key, value)

        try:
            self.repository.update(driver)
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("Driver conflicts with existing data") from exc

        self.db.refresh(driver)

        logger.info("Driver updated: %s", driver_id)

        return to_response(driver)

    def delete(self, driver_id: int) -> None:
        driver = self.repository.get_by_id(driver_id)

        if driver is None:
            raise NotFoundError("Driver not found")

        try:
            self.repository.delete(driver)
            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Driver is associated with existing records"
            ) from exc

        logger.info("Driver deleted: %s", driver_id)
