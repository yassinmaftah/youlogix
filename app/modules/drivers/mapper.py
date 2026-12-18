from app.modules.drivers.model import Driver
from app.modules.drivers.schemas import DriverResponse


def to_response(driver: Driver) -> DriverResponse:
    return DriverResponse(
        id=driver.id,
        first_name=driver.first_name,
        last_name=driver.last_name,
        phone=driver.phone,
        vehicle=driver.vehicle,
        zone_id=driver.zone_id,
    )
