from typing import Literal

from fastapi import APIRouter, Depends, Query, Response

from app.modules.senders.dependencies import get_sender_service
from app.modules.senders.schemas import (
    SenderCreate,
    SenderUpdate,
    SenderResponse,
)
from app.modules.senders.service import SenderService
from app.shared.pagination import PaginatedResponse


router = APIRouter(
    prefix="/senders",
    tags=["Senders"],
)


@router.post(
    "",
    response_model=SenderResponse,
    status_code=201,
)
def create_sender(
    data: SenderCreate,
    service: SenderService = Depends(get_sender_service),
) -> SenderResponse:

    return service.create(data)


@router.get(
    "",
    response_model=PaginatedResponse[SenderResponse],
)
def get_senders(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    search: str | None = None,
    order: Literal["asc", "desc"] = "asc",
    service: SenderService = Depends(get_sender_service),
) -> PaginatedResponse[SenderResponse]:

    return service.get_all(page, size, search, order)


@router.get("/{sender_id}", response_model=SenderResponse)
def get_sender(
    sender_id: int,
    service: SenderService = Depends(get_sender_service),
) -> SenderResponse:

    return service.get_by_id(sender_id)


@router.put("/{sender_id}", response_model=SenderResponse)
def update_sender(
    sender_id: int,
    data: SenderUpdate,
    service: SenderService = Depends(get_sender_service),
) -> SenderResponse:

    return service.update(sender_id, data)


@router.delete("/{sender_id}", status_code=204)
def delete_sender(
    sender_id: int,
    service: SenderService = Depends(get_sender_service),
) -> Response:

    service.delete(sender_id)

    return Response(status_code=204)
