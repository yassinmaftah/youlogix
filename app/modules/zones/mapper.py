from app.modules.zones.model import Zone
from app.modules.zones.schemas import ZoneResponse


def to_response(zone: Zone) -> ZoneResponse:
    return ZoneResponse(
        id=zone.id,
        name=zone.name,
        postal_code=zone.postal_code,
    )
