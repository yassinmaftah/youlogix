from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.zones.model import Zone


class ZoneRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, zone: Zone) -> Zone:
        self.db.add(zone)
        self.db.flush()
        return zone

    def get_by_id(self, zone_id: int) -> Zone | None:
        return self.db.get(Zone, zone_id)

    def get_all(
        self,
        offset: int,
        limit: int,
        search: str | None = None,
        order: str = "asc",
    ) -> tuple[list[Zone], int]:

        query = select(Zone)
        count_query = select(func.count()).select_from(Zone)

        if search:
            condition = or_(
                Zone.name.ilike(f"%{search}%"),
                Zone.postal_code.ilike(f"%{search}%"),
            )

            query = query.where(condition)
            count_query = count_query.where(condition)

        order_by = (
            Zone.id.desc() if order == "desc"
            else Zone.id.asc()
        )

        query = query.order_by(order_by).offset(offset).limit(limit)

        items = list(self.db.scalars(query).all())
        total = self.db.scalar(count_query) or 0

        return items, total

    def update(self, zone: Zone) -> Zone:
        self.db.flush()
        return zone

    def delete(self, zone: Zone) -> None:
        self.db.delete(zone)
        self.db.flush()
