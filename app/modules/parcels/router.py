from typing import Literal

from fastapi import APIRouter, Depends, Query, Response

from app.modules.auth.dependencies import require_roles
from app.modules.auth.enums import UserRole
from app.modules.auth.model import User
from app.modules.parcels.dependencies import get_parcel_service
from app.modules.parcels.enums import ParcelPriority, ParcelStatus
from app.modules.parcels.schemas import (
    ParcelCreate,
    ParcelUpdate,
    ParcelAssign,
    ParcelStatusUpdate,
    ParcelResponse,
    StatusHistoryResponse,
)
from app.modules.parcels.service import ParcelService
from app.shared.pagination import PaginatedResponse


router = APIRouter(
    prefix="/parcels",
    tags=["Parcels"],
)


manager_only = [
    Depends(require_roles(UserRole.GESTIONNAIRE))
]

parcel_reader = require_roles(
    UserRole.GESTIONNAIRE,
    UserRole.CLIENT_EXPEDITEUR,
    UserRole.LIVREUR,
)


@router.post(
    "",
    response_model=ParcelResponse,
    status_code=201,
)
def create_parcel(
    data: ParcelCreate,
    user: User = Depends(
        require_roles(
            UserRole.GESTIONNAIRE,
            UserRole.CLIENT_EXPEDITEUR,
        )
    ),
    service: ParcelService = Depends(get_parcel_service),
) -> ParcelResponse:

    return service.create(data, user)


@router.get(
    "",
    response_model=PaginatedResponse[ParcelResponse],
)
def get_parcels(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    search: str | None = None,
    order: Literal["asc", "desc"] = "asc",
    sort_by: Literal[
        "id",
        "weight",
        "priority",
        "status",
        "destination_city",
    ] = "id",
    status: ParcelStatus | None = None,
    priority: ParcelPriority | None = None,
    zone_id: int | None = Query(None, gt=0),
    driver_id: int | None = Query(None, gt=0),
    sender_id: int | None = Query(None, gt=0),
    recipient_id: int | None = Query(None, gt=0),
    user: User = Depends(parcel_reader),
    service: ParcelService = Depends(get_parcel_service),
) -> PaginatedResponse[ParcelResponse]:

    return service.get_all(
        user=user,
        page=page,
        size=size,
        search=search,
        order=order,
        sort_by=sort_by,
        status=status,
        priority=priority,
        zone_id=zone_id,
        driver_id=driver_id,
        sender_id=sender_id,
        recipient_id=recipient_id,
    )


@router.get(
    "/{parcel_id}",
    response_model=ParcelResponse,
)
def get_parcel(
    parcel_id: int,
    user: User = Depends(parcel_reader),
    service: ParcelService = Depends(get_parcel_service),
) -> ParcelResponse:

    return service.get_by_id(parcel_id, user)


@router.put(
    "/{parcel_id}",
    response_model=ParcelResponse,
    dependencies=manager_only,
)
def update_parcel(
    parcel_id: int,
    data: ParcelUpdate,
    service: ParcelService = Depends(get_parcel_service),
) -> ParcelResponse:

    return service.update(parcel_id, data)


@router.patch(
    "/{parcel_id}/assign",
    response_model=ParcelResponse,
    dependencies=manager_only,
)
def assign_driver(
    parcel_id: int,
    data: ParcelAssign,
    service: ParcelService = Depends(get_parcel_service),
) -> ParcelResponse:

    return service.assign_driver(parcel_id, data)


@router.patch(
    "/{parcel_id}/status",
    response_model=ParcelResponse,
)
def update_parcel_status(
    parcel_id: int,
    data: ParcelStatusUpdate,
    user: User = Depends(
        require_roles(
                UserRole.GESTIONNAIRE,
                UserRole.LIVREUR,
            )
        ),
    service: ParcelService = Depends(get_parcel_service),
) -> ParcelResponse:

    return service.update_status(parcel_id, data, user)

@router.get(
    "/{parcel_id}/history",
    response_model=list[StatusHistoryResponse],
    dependencies=manager_only,
)
def get_parcel_history(
    parcel_id: int,
    service: ParcelService = Depends(get_parcel_service),
) -> list[StatusHistoryResponse]:

    return service.get_history(parcel_id)


@router.delete(
    "/{parcel_id}",
    status_code=204,
    dependencies=manager_only,
)
def delete_parcel(
    parcel_id: int,
    service: ParcelService = Depends(get_parcel_service),
) -> Response:

    service.delete(parcel_id)

    return Response(status_code=204)