from datetime import date
from enum import StrEnum

from pydantic import BaseModel, Field, model_validator


class LeaveType(StrEnum):
    ANNUAL = "annual"
    SICK = "sick"
    CASUAL = "casual"


class EligibilityRequest(BaseModel):
    employee_id: str = Field(min_length=3, max_length=30, pattern=r"^[A-Z0-9-]+$")

    country_code: str = Field(min_length=2, max_length=2, pattern=r"^[A-Z]{2}$")

    leave_type: LeaveType

    start_date: date

    end_date: date

    @model_validator(mode="after")
    def validate_dates(self) -> "EligibilityRequest":
        if self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")

        if (self.end_date - self.start_date).days > 30:
            raise ValueError("A single request cannot exceed 31 calendar days")

        return self


class LeavePolicy(BaseModel):
    country_code: str
    policy_version: str
    annual_allowance_days: int
    carry_forward_days: int
    notice_days: int
    text: str


class EligibilityResult(BaseModel):
    employee_id: str
    leave_type: LeaveType
    requested_days: int
    available_days: int
    eligible: bool
    reason: str
