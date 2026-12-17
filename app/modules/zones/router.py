from typing import Literal

from fastapi import APIRouter, Depends, Query, Response

from app.modules.zones.dependencies import get_zone_service
from app.modules.zones.schemas import (
    ZoneCreate,
    ZoneUpdate,
    ZoneResponse,
)
from app.modules.zones.service import ZoneService
from app.shared.pagination import PaginatedResponse


router = APIRouter(
    prefix="/zones",
    tags=["Zones"],
)


@router.post("", response_model=ZoneResponse, status_code=201)
def create_zone(
    data: ZoneCreate,
    service: ZoneService = Depends(get_zone_service),
) -> ZoneResponse:

    return service.create(data)


@router.get("", response_model=PaginatedResponse[ZoneResponse])
def get_zones(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    search: str | None = None,
    order: Literal["asc", "desc"] = "asc",
    service: ZoneService = Depends(get_zone_service),
) -> PaginatedResponse[ZoneResponse]:

    return service.get_all(page, size, search, order)


@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(
    zone_id: int,
    service: ZoneService = Depends(get_zone_service),
) -> ZoneResponse:

    return service.get_by_id(zone_id)


@router.put("/{zone_id}", response_model=ZoneResponse)
def update_zone(
    zone_id: int,
    data: ZoneUpdate,
    service: ZoneService = Depends(get_zone_service),
) -> ZoneResponse:

    return service.update(zone_id, data)


@router.delete("/{zone_id}", status_code=204)
def delete_zone(
    zone_id: int,
    service: ZoneService = Depends(get_zone_service),
) -> Response:

    service.delete(zone_id)

    return Response(status_code=204)
