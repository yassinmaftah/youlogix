from app.core.exceptions import NotFoundError
from app.modules.public.mapper import to_response
from app.modules.public.repository import PublicTrackingRepository
from app.modules.public.schemas import PublicParcelStatus


class PublicTrackingService:
    def __init__(self, repository: PublicTrackingRepository):
        self.repository = repository

    def get_status(self, parcel_id: int) -> PublicParcelStatus:
        result = self.repository.get_latest(parcel_id)
        if result is None:
            raise NotFoundError("Parcel not found")
        return to_response(*result)
