from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.parcels.enums import ParcelPriority, ParcelStatus
from app.modules.parcels.model import Parcel, StatusHistory


class ParcelRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, parcel: Parcel) -> Parcel:
        self.db.add(parcel)
        self.db.flush()
        return parcel

    def get_by_id(
        self,
        parcel_id: int,
        for_update: bool = False,
    ) -> Parcel | None:

        query = select(Parcel).where(
            Parcel.id == parcel_id,
            Parcel.is_deleted.is_(False),
        )

        if for_update:
            query = query.with_for_update()

        return self.db.scalar(query)

    def get_all(
        self,
        offset: int,
        limit: int,
        search: str | None = None,
        order: str = "asc",
        sort_by: str = "id",
        status: ParcelStatus | None = None,
        priority: ParcelPriority | None = None,
        zone_id: int | None = None,
        driver_id: int | None = None,
        sender_id: int | None = None,
        recipient_id: int | None = None,
    ) -> tuple[list[Parcel], int]:

        conditions = [
            Parcel.is_deleted.is_(False)
        ]

        if search:
            conditions.append(
                or_(
                    Parcel.description.ilike(f"%{search}%"),
                    Parcel.destination_city.ilike(f"%{search}%"),
                )
            )

        if status is not None:
            conditions.append(Parcel.status == status)

        if priority is not None:
            conditions.append(Parcel.priority == priority)

        if zone_id is not None:
            conditions.append(Parcel.zone_id == zone_id)

        if driver_id is not None:
            conditions.append(Parcel.driver_id == driver_id)

        if sender_id is not None:
            conditions.append(Parcel.sender_id == sender_id)

        if recipient_id is not None:
            conditions.append(Parcel.recipient_id == recipient_id)

        query = select(Parcel).where(*conditions)

        count_query = (
            select(func.count())
            .select_from(Parcel)
            .where(*conditions)
        )

        sort_columns = {
            "id": Parcel.id,
            "weight": Parcel.weight,
            "priority": Parcel.priority,
            "status": Parcel.status,
            "destination_city": Parcel.destination_city,
        }

        column = sort_columns.get(sort_by, Parcel.id)

        order_by = (
            column.desc()
            if order == "desc"
            else column.asc()
        )

        query = (
            query.order_by(order_by, Parcel.id.asc())
            .offset(offset)
            .limit(limit)
        )

        items = list(self.db.scalars(query).all())
        total = self.db.scalar(count_query) or 0

        return items, total

    def update(self, parcel: Parcel) -> Parcel:
        self.db.flush()
        return parcel

    def delete(self, parcel: Parcel) -> None:
        parcel.is_deleted = True
        self.db.flush()


class StatusHistoryRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        history: StatusHistory,
    ) -> StatusHistory:

        self.db.add(history)
        self.db.flush()

        return history

    def get_by_parcel_id(
        self,
        parcel_id: int,
    ) -> list[StatusHistory]:

        query = (
            select(StatusHistory)
            .where(StatusHistory.parcel_id == parcel_id)
            .order_by(
                StatusHistory.timestamp.asc(),
                StatusHistory.id.asc(),
            )
        )

        return list(self.db.scalars(query).all())
