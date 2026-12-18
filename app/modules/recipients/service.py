import logging
from math import ceil

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.modules.recipients.mapper import to_response
from app.modules.recipients.model import Recipient
from app.modules.recipients.repository import RecipientRepository
from app.modules.recipients.schemas import (
    RecipientCreate,
    RecipientUpdate,
    RecipientResponse,
)
from app.shared.pagination import PaginatedResponse


logger = logging.getLogger(__name__)


class RecipientService:

    def __init__(
        self,
        repository: RecipientRepository,
        db: Session,
    ):
        self.repository = repository
        self.db = db

    def create(
        self,
        data: RecipientCreate,
    ) -> RecipientResponse:

        recipient = Recipient(**data.model_dump())

        self.repository.create(recipient)
        self.db.commit()
        self.db.refresh(recipient)

        logger.info("Recipient created: %s", recipient.id)

        return to_response(recipient)

    def get_by_id(
        self,
        recipient_id: int,
    ) -> RecipientResponse:

        recipient = self.repository.get_by_id(recipient_id)

        if recipient is None:
            raise NotFoundError("Recipient not found")

        return to_response(recipient)

    def get_all(
        self,
        page: int,
        size: int,
        search: str | None,
        order: str,
    ) -> PaginatedResponse[RecipientResponse]:

        recipients, total = self.repository.get_all(
            offset=(page - 1) * size,
            limit=size,
            search=search,
            order=order,
        )

        return PaginatedResponse(
            items=[to_response(r) for r in recipients],
            total=total,
            page=page,
            size=size,
            pages=ceil(total / size),
        )

    def update(
        self,
        recipient_id: int,
        data: RecipientUpdate,
    ) -> RecipientResponse:

        recipient = self.repository.get_by_id(recipient_id)

        if recipient is None:
            raise NotFoundError("Recipient not found")

        for key, value in data.model_dump().items():
            setattr(recipient, key, value)

        self.repository.update(recipient)
        self.db.commit()
        self.db.refresh(recipient)

        logger.info("Recipient updated: %s", recipient_id)

        return to_response(recipient)

    def delete(self, recipient_id: int) -> None:

        recipient = self.repository.get_by_id(recipient_id)

        if recipient is None:
            raise NotFoundError("Recipient not found")

        try:
            self.repository.delete(recipient)
            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Recipient is associated with existing parcels"
            ) from exc

        logger.info("Recipient deleted: %s", recipient_id)
