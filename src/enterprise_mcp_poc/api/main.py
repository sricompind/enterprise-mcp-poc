from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, HTTPException

from enterprise_mcp_poc.domain.models import EligibilityRequest
from enterprise_mcp_poc.repositories.synthetic_repository import (
    SyntheticLeaveRepository,
)
from enterprise_mcp_poc.services.leave_service import LeaveService, RecordNotFoundError

app = FastAPI(
    title="Enterprise MCP POC REST API",
    description="Synthetic Leave Management API",
    version="0.1.0",
)

# dependency composition
repository = SyntheticLeaveRepository()
service = LeaveService(repository)


def create_response(data: Any, operation: str) -> dict[str, Any]:
    """Create a consistent API response envelope."""

    return {
        "data": data,
        "metadata": {
            "request_id": str(uuid4()),
            "timestamp": datetime.now(UTC).isoformat(),
            "source": "synthetic-leave-repository",
            "api_version": "0.1.0",
            "operation": operation,
        },
        "warnings": ["Synthetic POC data.  Not connected to an HR system."],
    }


@app.get("/healthz")
def health_check():
    return {"status": "healthy"}


@app.get("/api/v1/resources/leave-policies/{country_code}")
def get_leave_policy(country_code: str):

    try:
        policy = service.get_policy(country_code)

        return create_response(data=policy.model_dump(), operation="get_leave_policy")

    except RecordNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/v1/tools/check-leave-eligibility")
def check_leave_eligibility(request: EligibilityRequest):

    try:
        result = service.check_eligibility(request)

        return create_response(
            data=result.model_dump(), operation="check_leave_eligibility"
        )

    except RecordNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
