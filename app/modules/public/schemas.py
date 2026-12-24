from datetime import datetime

from pydantic import BaseModel

from app.modules.parcels.enums import ParcelStatus


class PublicParcelStatus(BaseModel):
    status: ParcelStatus
    last_updated: datetime
    destination_city: str
