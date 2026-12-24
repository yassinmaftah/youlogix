from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import app.core.models
from app.core.exceptions import BusinessRuleError, ForbiddenError, NotFoundError
from app.modules.auth.enums import UserRole
from app.modules.parcels.enums import ParcelStatus
from app.modules.parcels.mapper import to_history_response, to_response
from app.modules.parcels.model import Parcel, StatusHistory
from app.modules.parcels.schemas import ParcelAssign, ParcelCreate, ParcelStatusUpdate
from app.modules.parcels.service import ParcelService
from app.modules.public.service import PublicTrackingService

DATA = dict(description="Box", weight=2.5, destination_city="Marrakech",
            sender_id=1, recipient_id=2, zone_id=3)
MANAGER = SimpleNamespace(id=1, role=UserRole.GESTIONNAIRE)
DRIVER = SimpleNamespace(id=2, role=UserRole.LIVREUR, driver_id=4)
OTHER = SimpleNamespace(id=3, role=UserRole.LIVREUR, driver_id=99)


@pytest.fixture
def service():
    repos = [Mock() for _ in range(6)]
    return ParcelService(*repos, db=Mock())


@pytest.fixture
def parcel():
    return Parcel(id=10, **ParcelCreate(**DATA).model_dump(),
                  status=ParcelStatus.CREATED, driver_id=4, is_deleted=False)


def test_create_history(service):
    service.repository.create.side_effect = lambda p: setattr(p, "id", 10)
    response = service.create(ParcelCreate(**DATA), MANAGER)
    assert response.status == ParcelStatus.CREATED
    record = service.history_repository.create.call_args.args[0]
    assert record.parcel_id == 10 and record.old_status is None
    assert record.new_status == ParcelStatus.CREATED
    service.db.commit.assert_called_once()


def test_assign(service, parcel):
    service.repository.get_by_id.return_value = parcel
    service.driver_repository.get_by_id.return_value = SimpleNamespace(id=4, zone_id=3)
    assert service.assign_driver(10, ParcelAssign(driver_id=4)).driver_id == 4
    service.driver_repository.get_by_id.return_value.zone_id = 9
    with pytest.raises(BusinessRuleError):
        service.assign_driver(10, ParcelAssign(driver_id=4))


def test_transitions(service, parcel):
    service.repository.get_by_id.return_value = parcel
    service.driver_repository.get_by_id.return_value = SimpleNamespace(id=4, zone_id=3)
    with pytest.raises(BusinessRuleError):
        service.update_status(10, ParcelStatusUpdate(status="delivered"), DRIVER)
    for status in ("collected", "in_stock", "in_transit", "delivered"):
        assert service.update_status(10, ParcelStatusUpdate(status=status), DRIVER).status == status
    assert service.history_repository.create.call_count == 4


def test_driver_ownership(service, parcel):
    service.repository.get_by_id.return_value = parcel
    with pytest.raises(ForbiddenError):
        service.update_status(10, ParcelStatusUpdate(status="collected"), OTHER)
    with pytest.raises(ForbiddenError):
        service.get_by_id(10, OTHER)
    service.db.commit.assert_not_called()


def test_mappers_and_public(parcel):
    history = StatusHistory(id=1, parcel_id=10, old_status=None,
                            new_status=ParcelStatus.CREATED,
                            timestamp=datetime.now(UTC), driver_id=4)
    assert to_response(parcel).id == 10
    assert to_history_response(history).timestamp == history.timestamp
    repo = Mock()
    repo.get_latest.return_value = (parcel, history)
    service = PublicTrackingService(repo)
    assert set(service.get_status(10).model_dump()) == {
        "status", "last_updated", "destination_city"}
    repo.get_latest.return_value = None
    with pytest.raises(NotFoundError):
        service.get_status(99)
