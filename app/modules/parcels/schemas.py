from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.modules.parcels.enums import ParcelPriority, ParcelStatus


class ParcelBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    description: str = Field(min_length=1)
    weight: float = Field(gt=0, allow_inf_nan=False)
    priority: ParcelPriority = ParcelPriority.NORMAL
    destination_city: str = Field(min_length=1, max_length=100)

    sender_id: int = Field(gt=0)
    recipient_id: int = Field(gt=0)
    zone_id: int = Field(gt=0)


class ParcelCreate(ParcelBase):
    pass


class ParcelUpdate(ParcelBase):
    pass


class ParcelAssign(BaseModel):
    driver_id: int = Field(gt=0)


class ParcelStatusUpdate(BaseModel):
    status: ParcelStatus


class ParcelResponse(ParcelBase):
    id: int
    status: ParcelStatus
    driver_id: int | None


class StatusHistoryResponse(BaseModel):
    id: int
    parcel_id: int
    old_status: ParcelStatus | None
    new_status: ParcelStatus
    timestamp: datetime
    driver_id: int | None
