from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.drivers.model import Driver


class DriverRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, driver: Driver) -> Driver:
        self.db.add(driver)
        self.db.flush()
        return driver

    def get_by_id(self, driver_id: int) -> Driver | None:
        return self.db.get(Driver, driver_id)

    def get_all(
        self,
        offset: int,
        limit: int,
        search: str | None = None,
        order: str = "asc",
        zone_id: int | None = None,
    ) -> tuple[list[Driver], int]:

        query = select(Driver)
        count_query = select(func.count()).select_from(Driver)

        if search:
            condition = or_(
                Driver.first_name.ilike(f"%{search}%"),
                Driver.last_name.ilike(f"%{search}%"),
                Driver.vehicle.ilike(f"%{search}%"),
            )

            query = query.where(condition)
            count_query = count_query.where(condition)

        if zone_id is not None:
            query = query.where(Driver.zone_id == zone_id)
            count_query = count_query.where(
                Driver.zone_id == zone_id
            )

        order_by = (
            Driver.id.desc() if order == "desc"
            else Driver.id.asc()
        )

        query = query.order_by(order_by).offset(offset).limit(limit)

        items = list(self.db.scalars(query).all())
        total = self.db.scalar(count_query) or 0

        return items, total

    def update(self, driver: Driver) -> Driver:
        self.db.flush()
        return driver

    def delete(self, driver: Driver) -> None:
        self.db.delete(driver)
        self.db.flush()
