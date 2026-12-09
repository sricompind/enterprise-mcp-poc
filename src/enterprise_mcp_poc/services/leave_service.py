from datetime import date, timedelta

from enterprise_mcp_poc.domain.interfaces import LeaveRepository
from enterprise_mcp_poc.domain.models import (
    EligibilityRequest,
    EligibilityResult,
    LeavePolicy,
)


class RecordNotFoundError(Exception):
    """Raised when a requested business record is missing."""


class LeaveService:
    """Business operations for leave management."""

    def __init__(self, repository: LeaveRepository):
        self.repository = repository

    def get_policy(self, country_code: str) -> LeavePolicy:
        policy = self.repository.get_policy(country_code)

        if policy is None:
            raise RecordNotFoundError(
                f"Leave policy not found for country: {country_code}"
            )

        return policy

    def check_eligibility(self, request: EligibilityRequest) -> EligibilityResult:

        # Verify that the requested country has a policy.
        self.get_policy(request.country_code)

        available_days = self.repository.get_leave_balance(
            request.employee_id, request.leave_type
        )

        if available_days is None:
            raise RecordNotFoundError(f"Employee not found: {request.employee_id}")

        requested_days = self._calculate_business_days(
            request.start_date, request.end_date
        )

        eligible = requested_days > 0 and requested_days <= available_days

        if requested_days == 0:
            reason = "The requested period contains no business days."
        elif eligible:
            reason = "The employee has sufficient available leave balance."
        else:
            reason = "Requested leave exceeds the available balance."

        return EligibilityResult(
            employee_id=request.employee_id,
            leave_type=request.leave_type,
            requested_days=requested_days,
            available_days=available_days,
            eligible=eligible,
            reason=reason,
        )

    @staticmethod
    def _calculate_business_days(start_date: date, end_date: date) -> int:
        """Count weekdays, inclusive of start and end dates."""

        current_date = start_date
        business_days = 0

        while current_date <= end_date:
            if current_date.weekday() < 5:
                business_days += 1

            current_date += timedelta(days=1)

        return business_days
