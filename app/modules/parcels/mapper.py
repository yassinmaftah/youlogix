from app.modules.parcels.model import Parcel, StatusHistory
from app.modules.parcels.schemas import (
    ParcelResponse,
    StatusHistoryResponse,
)


def to_response(parcel: Parcel) -> ParcelResponse:
    return ParcelResponse(
        id=parcel.id,
        description=parcel.description,
        weight=parcel.weight,
        priority=parcel.priority,
        status=parcel.status,
        destination_city=parcel.destination_city,
        sender_id=parcel.sender_id,
        recipient_id=parcel.recipient_id,
        driver_id=parcel.driver_id,
        zone_id=parcel.zone_id,
    )


def to_history_response(
    history: StatusHistory,
) -> StatusHistoryResponse:

    return StatusHistoryResponse(
        id=history.id,
        parcel_id=history.parcel_id,
        old_status=history.old_status,
        new_status=history.new_status,
        timestamp=history.timestamp,
        driver_id=history.driver_id,
    )
