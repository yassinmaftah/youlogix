from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.parcels.model import Parcel, StatusHistory


class PublicTrackingRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_latest(self, parcel_id: int) -> tuple[Parcel, StatusHistory] | None:
        query = (
            select(Parcel, StatusHistory)
            .join(StatusHistory, StatusHistory.parcel_id == Parcel.id)
            .where(Parcel.id == parcel_id, Parcel.is_deleted.is_(False))
            .order_by(StatusHistory.timestamp.desc(), StatusHistory.id.desc())
            .limit(1)
        )
        row = self.db.execute(query).first()
        return (row[0], row[1]) if row is not None else None
