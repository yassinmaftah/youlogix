from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.senders.model import Sender


class SenderRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, sender: Sender) -> Sender:
        self.db.add(sender)
        self.db.flush()
        return sender

    def get_by_id(self, sender_id: int) -> Sender | None:
        return self.db.get(Sender, sender_id)

    def get_by_email(self, email: str) -> Sender | None:
        query = select(Sender).where(Sender.email == email)
        return self.db.scalar(query)

    def get_all(self,offset: int,limit: int,
                search: str | None = None,
                order: str = "asc",
    ) -> tuple[list[Sender], int]:

        query = select(Sender)
        count_query = select(func.count()).select_from(Sender)

        if search:
            condition = or_(
                Sender.first_name.ilike(f"%{search}%"),
                Sender.last_name.ilike(f"%{search}%"),
                Sender.email.ilike(f"%{search}%"),
            )

            query = query.where(condition)
            count_query = count_query.where(condition)

        order_by = (
            Sender.id.desc()
            if order == "desc"
            else Sender.id.asc()
        )

        query = (
            query.order_by(order_by)
            .offset(offset)
            .limit(limit)
        )

        items = list(self.db.scalars(query).all())
        total = self.db.scalar(count_query) or 0

        return items, total

    def update(self, sender: Sender) -> Sender:
        self.db.flush()
        return sender

    def delete(self, sender: Sender) -> None:
        self.db.delete(sender)
        self.db.flush()
