from typing import Protocol

from enterprise_mcp_poc.domain.models import LeavePolicy, LeaveType


class LeaveRepository(Protocol):
    """
    Contract for accessing leave-related data.

    Implementations may use Synthetic data,
    databases, REST APIs, or enterprise HR systems.
    """

    def get_policy(self, country_code: str) -> LeavePolicy | None:
        """Retrieve a leave policy for a country."""
        ...

    def get_leave_balance(self, employee_id: str, leave_type: LeaveType) -> int | None:
        """Retrieve an employee's available leave balance."""
        ...
