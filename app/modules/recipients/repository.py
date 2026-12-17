from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.recipients.model import Recipient


class RecipientRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, recipient: Recipient) -> Recipient:
        self.db.add(recipient)
        self.db.flush()
        return recipient

    def get_by_id(self, recipient_id: int) -> Recipient | None:
        return self.db.get(Recipient, recipient_id)

    def get_all(
        self,
        offset: int,
        limit: int,
        search: str | None = None,
        order: str = "asc",
    ) -> tuple[list[Recipient], int]:

        query = select(Recipient)
        count_query = select(func.count()).select_from(Recipient)

        if search:
            condition = or_(
                Recipient.first_name.ilike(f"%{search}%"),
                Recipient.last_name.ilike(f"%{search}%"),
                Recipient.email.ilike(f"%{search}%"),
            )

            query = query.where(condition)
            count_query = count_query.where(condition)

        order_by = (
            Recipient.id.desc()
            if order == "desc"
            else Recipient.id.asc()
        )

        query = (
            query.order_by(order_by)
            .offset(offset)
            .limit(limit)
        )

        items = list(self.db.scalars(query).all())
        total = self.db.scalar(count_query) or 0

        return items, total

    def update(self, recipient: Recipient) -> Recipient:
        self.db.flush()
        return recipient

    def delete(self, recipient: Recipient) -> None:
        self.db.delete(recipient)
        self.db.flush()
