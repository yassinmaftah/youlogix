from fastapi import APIRouter, Depends, Path

from app.modules.public.dependencies import get_public_service
from app.modules.public.schemas import PublicParcelStatus
from app.modules.public.service import PublicTrackingService


router = APIRouter(prefix="/public", tags=["Public tracking"])


@router.get("/colis/{id}/statut", response_model=PublicParcelStatus)
def get_parcel_status(
    id: int = Path(gt=0),
    service: PublicTrackingService = Depends(get_public_service),
) -> PublicParcelStatus:
    return service.get_status(id)
