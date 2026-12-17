import logging
from math import ceil

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.modules.senders.mapper import to_response
from app.modules.senders.model import Sender
from app.modules.senders.repository import SenderRepository
from app.modules.senders.schemas import (
    SenderCreate,
    SenderUpdate,
    SenderResponse,
)
from app.shared.pagination import PaginatedResponse


logger = logging.getLogger(__name__)


class SenderService:

    def __init__(self,repository: SenderRepository,db: Session,):
        self.repository = repository
        self.db = db

    def create(self, data: SenderCreate) -> SenderResponse:

        if self.repository.get_by_email(data.email):
            raise ConflictError("Sender email already exists")

        sender = Sender(**data.model_dump())

        try:
            self.repository.create(sender)
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Sender could not be created"
            ) from exc

        self.db.refresh(sender)

        logger.info("Sender created: %s", sender.id)

        return to_response(sender)

    def get_by_id(self, sender_id: int) -> SenderResponse:
        sender = self.repository.get_by_id(sender_id)

        if sender is None:
            raise NotFoundError("Sender not found")

        return to_response(sender)

    def get_all(
        self,
        page: int,
        size: int,
        search: str | None,
        order: str,
    ) -> PaginatedResponse[SenderResponse]:

        offset = (page - 1) * size

        senders, total = self.repository.get_all(
            offset=offset,
            limit=size,
            search=search,
            order=order,
        )

        return PaginatedResponse(
            items=[to_response(sender) for sender in senders],
            total=total,
            page=page,
            size=size,
            pages=ceil(total / size),
        )

    def update(
        self,
        sender_id: int,
        data: SenderUpdate,
    ) -> SenderResponse:

        sender = self.repository.get_by_id(sender_id)

        if sender is None:
            raise NotFoundError("Sender not found")

        existing = self.repository.get_by_email(data.email)

        if existing and existing.id != sender_id:
            raise ConflictError("Sender email already exists")

        for key, value in data.model_dump().items():
            setattr(sender, key, value)

        try:
            self.repository.update(sender)
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Sender could not be updated"
            ) from exc

        self.db.refresh(sender)

        logger.info("Sender updated: %s", sender_id)

        return to_response(sender)

    def delete(self, sender_id: int) -> None:

        sender = self.repository.get_by_id(sender_id)

        if sender is None:
            raise NotFoundError("Sender not found")

        try:
            self.repository.delete(sender)
            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError(
                "Sender is associated with existing parcels"
            ) from exc

        logger.info("Sender deleted: %s", sender_id)
