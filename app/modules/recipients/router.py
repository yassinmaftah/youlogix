from typing import Literal

from fastapi import APIRouter, Depends, Query, Response

from app.modules.recipients.dependencies import get_recipient_service
from app.modules.recipients.schemas import (
    RecipientCreate,
    RecipientUpdate,
    RecipientResponse,
)
from app.modules.recipients.service import RecipientService
from app.shared.pagination import PaginatedResponse


router = APIRouter(
    prefix="/recipients",
    tags=["Recipients"],
)


@router.post(
    "",
    response_model=RecipientResponse,
    status_code=201,
)
def create_recipient(
    data: RecipientCreate,
    service: RecipientService = Depends(get_recipient_service),
) -> RecipientResponse:

    return service.create(data)


@router.get(
    "",
    response_model=PaginatedResponse[RecipientResponse],
)
def get_recipients(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    search: str | None = None,
    order: Literal["asc", "desc"] = "asc",
    service: RecipientService = Depends(get_recipient_service),
) -> PaginatedResponse[RecipientResponse]:

    return service.get_all(page, size, search, order)


@router.get("/{recipient_id}", response_model=RecipientResponse)
def get_recipient(
    recipient_id: int,
    service: RecipientService = Depends(get_recipient_service),
) -> RecipientResponse:

    return service.get_by_id(recipient_id)


@router.put("/{recipient_id}", response_model=RecipientResponse)
def update_recipient(
    recipient_id: int,
    data: RecipientUpdate,
    service: RecipientService = Depends(get_recipient_service),
) -> RecipientResponse:

    return service.update(recipient_id, data)


@router.delete("/{recipient_id}", status_code=204)
def delete_recipient(
    recipient_id: int,
    service: RecipientService = Depends(get_recipient_service),
) -> Response:

    service.delete(recipient_id)

    return Response(status_code=204)
