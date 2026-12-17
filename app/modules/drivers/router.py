from typing import Literal

from fastapi import APIRouter, Depends, Query, Response

from app.modules.drivers.dependencies import get_driver_service
from app.modules.drivers.schemas import (
    DriverCreate,
    DriverUpdate,
    DriverResponse,
)
from app.modules.drivers.service import DriverService
from app.shared.pagination import PaginatedResponse


router = APIRouter(
    prefix="/drivers",
    tags=["Drivers"],
)


@router.post("", response_model=DriverResponse, status_code=201)
def create_driver(
    data: DriverCreate,
    service: DriverService = Depends(get_driver_service),
) -> DriverResponse:

    return service.create(data)


@router.get("", response_model=PaginatedResponse[DriverResponse])
def get_drivers(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    search: str | None = None,
    order: Literal["asc", "desc"] = "asc",
    zone_id: int | None = Query(None, gt=0),
    service: DriverService = Depends(get_driver_service),
) -> PaginatedResponse[DriverResponse]:

    return service.get_all(
        page, size, search, order, zone_id
    )


@router.get("/{driver_id}", response_model=DriverResponse)
def get_driver(
    driver_id: int,
    service: DriverService = Depends(get_driver_service),
) -> DriverResponse:

    return service.get_by_id(driver_id)


@router.put("/{driver_id}", response_model=DriverResponse)
def update_driver(
    driver_id: int,
    data: DriverUpdate,
    service: DriverService = Depends(get_driver_service),
) -> DriverResponse:

    return service.update(driver_id, data)


@router.delete("/{driver_id}", status_code=204)
def delete_driver(
    driver_id: int,
    service: DriverService = Depends(get_driver_service),
) -> Response:

    service.delete(driver_id)

    return Response(status_code=204)
