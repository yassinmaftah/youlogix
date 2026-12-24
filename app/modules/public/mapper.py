from app.modules.parcels.model import Parcel, StatusHistory
from app.modules.public.schemas import PublicParcelStatus


def to_response(parcel: Parcel, history: StatusHistory) -> PublicParcelStatus:
    return PublicParcelStatus(
        status=history.new_status,
        last_updated=history.timestamp,
        destination_city=parcel.destination_city,
    )
