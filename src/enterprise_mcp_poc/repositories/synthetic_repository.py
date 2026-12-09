from enterprise_mcp_poc.domain.models import LeavePolicy, LeaveType


class SyntheticLeaveRepository:
    """
    In-memory repository containing synthetic leave data.

    this repository will eventually be replaced by
    an enterprise HR system integration.
    """

    def __init__(self):
        self._balances = {
            "EMP-1001": {LeaveType.ANNUAL: 14, LeaveType.SICK: 8, LeaveType.CASUAL: 4},
            "EMP-1002": {LeaveType.ANNUAL: 5, LeaveType.SICK: 10, LeaveType.CASUAL: 2},
        }

        self._policies = {
            "IN": LeavePolicy(
                country_code="IN",
                policy_version="2026.1",
                annual_allowance_days=20,
                carry_forward_days=10,
                notice_days=5,
                text=(
                    "Annual leave should normally be requested "
                    "at least five calendar days in advance.  "
                    "Manager approval is required."
                ),
            )
        }

    def get_policy(self, country_code: str) -> LeavePolicy | None:
        return self._policies.get(country_code.upper())

    def get_leave_balance(self, employee_id: str, leave_type: LeaveType) -> int | None:
        employee_balances = self._balances.get(employee_id)

        if employee_balances is None:
            return None

        return employee_balances.get(leave_type, 0)
