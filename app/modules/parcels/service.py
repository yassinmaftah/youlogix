import logging
from math import ceil

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError,
)
from app.modules.parcels.enums import ParcelPriority, ParcelStatus
from app.modules.parcels.model import Parcel, StatusHistory
from app.modules.parcels.mapper import (
    to_response,
    to_history_response,
)
from app.modules.parcels.repository import (
    ParcelRepository,
    StatusHistoryRepository,
)
from app.modules.parcels.schemas import (
    ParcelCreate,
    ParcelUpdate,
    ParcelAssign,
    ParcelStatusUpdate,
    ParcelResponse,
    StatusHistoryResponse,
)
from app.modules.senders.repository import SenderRepository
from app.modules.recipients.repository import RecipientRepository
from app.modules.drivers.repository import DriverRepository
from app.modules.zones.repository import ZoneRepository
from app.shared.pagination import PaginatedResponse

from app.core.exceptions import ForbiddenError
from app.modules.auth.enums import UserRole
from app.modules.auth.model import User


logger = logging.getLogger(__name__)


ALLOWED_TRANSITIONS = {
    ParcelStatus.CREATED: {ParcelStatus.COLLECTED},
    ParcelStatus.COLLECTED: {ParcelStatus.IN_STOCK},
    ParcelStatus.IN_STOCK: {ParcelStatus.IN_TRANSIT},
    ParcelStatus.IN_TRANSIT: {ParcelStatus.DELIVERED},
    ParcelStatus.DELIVERED: set(),
}


class ParcelService:

    def __init__(
        self,
        repository: ParcelRepository,
        history_repository: StatusHistoryRepository,
        sender_repository: SenderRepository,
        recipient_repository: RecipientRepository,
        driver_repository: DriverRepository,
        zone_repository: ZoneRepository,
        db: Session,
    ):
        self.repository = repository
        self.history_repository = history_repository
        self.sender_repository = sender_repository
        self.recipient_repository = recipient_repository
        self.driver_repository = driver_repository
        self.zone_repository = zone_repository
        self.db = db

    def _get_parcel(
        self,
        parcel_id: int,
        for_update: bool = False,
    ) -> Parcel:

        parcel = self.repository.get_by_id(
            parcel_id,
            for_update=for_update,
        )

        if parcel is None:
            raise NotFoundError("Parcel not found")

        return parcel

    def _validate_relations(
        self,
        sender_id: int,
        recipient_id: int,
        zone_id: int,
    ) -> None:

        if self.sender_repository.get_by_id(sender_id) is None:
            raise NotFoundError("Sender not found")

        if self.recipient_repository.get_by_id(recipient_id) is None:
            raise NotFoundError("Recipient not found")

        if self.zone_repository.get_by_id(zone_id) is None:
            raise NotFoundError("Zone not found")

    def _record_history(
        self,
        parcel: Parcel,
        old_status: ParcelStatus | None,
    ) -> None:

        history = StatusHistory(
            parcel_id=parcel.id,
            old_status=old_status,
            new_status=parcel.status,
            driver_id=parcel.driver_id,
        )

        self.history_repository.create(history)

    def create(
        self,
        data: ParcelCreate,
        user: User,
    ) -> ParcelResponse:

        if user.role == UserRole.CLIENT_EXPEDITEUR:

            if (
                user.sender_id is None
                or data.sender_id != user.sender_id
            ):
                raise ForbiddenError(
                    "You can only create parcels for yourself"
                )

        elif user.role != UserRole.GESTIONNAIRE:
            raise ForbiddenError("Insufficient permissions")

        self._validate_relations(
            data.sender_id,
            data.recipient_id,
            data.zone_id,
        )

        parcel = Parcel(
            **data.model_dump(),
            status=ParcelStatus.CREATED,
            is_deleted=False,
        )

        try:
            self.repository.create(parcel)

            self._record_history(
                parcel,
                old_status=None,
            )

            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Parcel could not be created"
            ) from exc

        self.db.refresh(parcel)

        logger.info(
            "Parcel %s created by user %s",
            parcel.id,
            user.id,
        )

        return to_response(parcel)

    def get_by_id(self, parcel_id: int,user: User) -> ParcelResponse:

        parcel = self._get_parcel(parcel_id)
        self._ensure_access(parcel, user)
        return to_response(parcel)

    def get_all(
        self,
        user: User,
        page: int,
        size: int,
        search: str | None = None,
        order: str = "asc",
        sort_by: str = "id",
        status: ParcelStatus | None = None,
        priority: ParcelPriority | None = None,
        zone_id: int | None = None,
        driver_id: int | None = None,
        sender_id: int | None = None,
        recipient_id: int | None = None,
    ) -> PaginatedResponse[ParcelResponse]:

        if user.role == UserRole.CLIENT_EXPEDITEUR:

            if user.sender_id is None:
                raise ForbiddenError("Sender profile required")

            if sender_id is not None and sender_id != user.sender_id:
                raise ForbiddenError("Cannot access another sender's parcels")

            sender_id = user.sender_id

        elif user.role == UserRole.LIVREUR:

            if user.driver_id is None:
                raise ForbiddenError("Driver profile required")

            if driver_id is not None and driver_id != user.driver_id:
                raise ForbiddenError("Cannot access another driver's parcels")

            driver_id = user.driver_id

        elif user.role != UserRole.GESTIONNAIRE:
            raise ForbiddenError("Insufficient permissions")

        parcels, total = self.repository.get_all(
            offset=(page - 1) * size,
            limit=size,
            search=search,
            order=order,
            sort_by=sort_by,
            status=status,
            priority=priority,
            zone_id=zone_id,
            driver_id=driver_id,
            sender_id=sender_id,
            recipient_id=recipient_id,
        )

        return PaginatedResponse(
            items=[to_response(parcel) for parcel in parcels],
            total=total,
            page=page,
            size=size,
            pages=ceil(total / size),
        )

    def update(
        self,
        parcel_id: int,
        data: ParcelUpdate,
    ) -> ParcelResponse:

        parcel = self._get_parcel(
            parcel_id,
            for_update=True,
        )

        if parcel.status != ParcelStatus.CREATED:
            raise BusinessRuleError(
                "Only created parcels can be edited"
            )

        self._validate_relations(
            data.sender_id,
            data.recipient_id,
            data.zone_id,
        )

        if parcel.driver_id is not None:
            driver = self.driver_repository.get_by_id(
                parcel.driver_id
            )

            if driver is None or driver.zone_id != data.zone_id:
                raise BusinessRuleError(
                    "Assigned driver does not belong to the new zone"
                )

        for key, value in data.model_dump().items():
            setattr(parcel, key, value)

        try:
            self.repository.update(parcel)
            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Parcel could not be updated"
            ) from exc

        self.db.refresh(parcel)

        logger.info("Parcel updated: %s", parcel_id)

        return to_response(parcel)

    def assign_driver(
        self,
        parcel_id: int,
        data: ParcelAssign,
    ) -> ParcelResponse:

        parcel = self._get_parcel(
            parcel_id,
            for_update=True,
        )

        if parcel.status not in {
            ParcelStatus.CREATED,
            ParcelStatus.IN_STOCK,
        }:
            raise BusinessRuleError(
                "Driver assignment is not allowed at this status"
            )

        driver = self.driver_repository.get_by_id(
            data.driver_id
        )

        if driver is None:
            raise NotFoundError("Driver not found")

        if driver.zone_id != parcel.zone_id:
            raise BusinessRuleError(
                "Driver does not belong to the parcel zone"
            )

        parcel.driver_id = driver.id

        try:
            self.repository.update(parcel)
            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Driver could not be assigned"
            ) from exc

        self.db.refresh(parcel)

        logger.info(
            "Driver %s assigned to parcel %s",
            driver.id,
            parcel.id,
        )

        return to_response(parcel)

    def update_status(
        self,
        parcel_id: int,
        data: ParcelStatusUpdate,
        user: User,
    ) -> ParcelResponse:

        if user.role not in {
            UserRole.GESTIONNAIRE,
            UserRole.LIVREUR,
        }:
            raise ForbiddenError("Insufficient permissions")

        parcel = self._get_parcel(
            parcel_id,
            for_update=True,
        )

        self._ensure_access(parcel, user)

        old_status = parcel.status
        new_status = data.status

        if new_status not in ALLOWED_TRANSITIONS[old_status]:
            raise BusinessRuleError(
                f"Invalid status transition: "
                f"{old_status.value} -> {new_status.value}"
            )

        if parcel.driver_id is None:
            raise BusinessRuleError(
                "A driver must be assigned before changing status"
            )

        driver = self.driver_repository.get_by_id(
            parcel.driver_id
        )

        if driver is None or driver.zone_id != parcel.zone_id:
            raise BusinessRuleError(
                "Assigned driver does not belong to the parcel zone"
            )

        parcel.status = new_status

        try:
            self.repository.update(parcel)

            self._record_history(
                parcel,
                old_status=old_status,
            )

            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Parcel status could not be updated"
            ) from exc

        self.db.refresh(parcel)

        logger.info(
            "Parcel %s status changed: %s -> %s by user %s",
            parcel.id,
            old_status.value,
            new_status.value,
            user.id,
        )

        return to_response(parcel)


    def get_history(
        self,
        parcel_id: int,
    ) -> list[StatusHistoryResponse]:

        self._get_parcel(parcel_id)

        histories = self.history_repository.get_by_parcel_id(
            parcel_id
        )

        return [
            to_history_response(history)
            for history in histories
        ]

    def delete(self, parcel_id: int) -> None:

        parcel = self._get_parcel(
            parcel_id,
            for_update=True,
        )

        if parcel.status != ParcelStatus.CREATED:
            raise BusinessRuleError(
                "Only created parcels can be deleted"
            )

        try:
            self.repository.delete(parcel)
            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Parcel could not be deleted"
            ) from exc

        logger.info("Parcel deleted: %s", parcel_id)

    def _ensure_access(
        self,
        parcel: Parcel,
        user: User,
    ) -> None:

        if user.role == UserRole.GESTIONNAIRE:
            return

        if user.role == UserRole.CLIENT_EXPEDITEUR:
            if (
                user.sender_id is not None
                and parcel.sender_id == user.sender_id
            ):
                return

        if user.role == UserRole.LIVREUR:
            if (
                user.driver_id is not None
                and parcel.driver_id == user.driver_id
            ):
                return

        raise ForbiddenError("You cannot access this parcel")