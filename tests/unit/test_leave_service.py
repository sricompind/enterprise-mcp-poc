import pytest

from enterprise_mcp_poc.domain.models import EligibilityRequest
from enterprise_mcp_poc.repositories.synthetic_repository import (
    SyntheticLeaveRepository,
)
from enterprise_mcp_poc.services.leave_service import LeaveService, RecordNotFoundError


@pytest.fixture
def service() -> LeaveService:
    repository = SyntheticLeaveRepository()
    return LeaveService(repository)


def create_request(
    employee_id: str, start_date: str, end_date: str
) -> EligibilityRequest:
    return EligibilityRequest(
        employee_id=employee_id,
        country_code="IN",
        leave_type="annual",
        start_date=start_date,
        end_date=end_date,
    )


def test_sufficient_balance(service: LeaveService):
    request = create_request("EMP-1001", "2026-12-21", "2026-12-24")

    result = service.check_eligibility(request)

    assert result.requested_days == 4
    assert result.available_days == 14
    assert result.eligible is True


def test_insufficient_balance(service: LeaveService):
    request = create_request("EMP-1002", "2026-12-21", "2026-12-30")

    result = service.check_eligibility(request)

    assert result.requested_days == 8
    assert result.available_days == 5
    assert result.eligible is False


def test_weekend_only_request(service: LeaveService):
    request = create_request("EMP-1001", "2026-12-26", "2026-12-27")

    result = service.check_eligibility(request)

    assert result.requested_days == 0
    assert result.eligible is False


def test_unknown_employee(service: LeaveService):
    request = create_request("EMP-9999", "2026-12-21", "2026-12-24")

    with pytest.raises(RecordNotFoundError):
        service.check_eligibility(request)


def test_unknown_country(service: LeaveService):
    with pytest.raises(RecordNotFoundError):
        service.get_policy("US")
