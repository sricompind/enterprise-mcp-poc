from fastapi.testclient import TestClient

from enterprise_mcp_poc.api.main import app

client = TestClient(app)

BASE_URL = "/api/v1"


def valid_request() -> dict:
    return {
        "employee_id": "EMP-1001",
        "country_code": "IN",
        "leave_type": "annual",
        "start_date": "2026-12-21",
        "end_date": "2026-12-24",
    }


def test_health_check():
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_get_leave_policy():
    response = client.get(f"{BASE_URL}/resources/leave-policies/IN")

    assert response.status_code == 200

    body = response.json()

    assert body["data"]["country_code"] == "IN"
    assert body["data"]["policy_version"] == "2026.1"
    assert body["metadata"]["source"] == "synthetic-leave-repository"


def test_check_leave_eligibility():
    response = client.post(
        f"{BASE_URL}/tools/check-leave-eligibility", json=valid_request()
    )

    assert response.status_code == 200

    data = response.json()["data"]

    assert data["employee_id"] == "EMP-1001"
    assert data["requested_days"] == 4
    assert data["available_days"] == 14
    assert data["eligible"] is True


def test_invalid_date_range():
    payload = valid_request()
    payload["start_date"] = "2026-12-24"
    payload["end_date"] = "2026-12-21"

    response = client.post(f"{BASE_URL}/tools/check-leave-eligibility", json=payload)

    assert response.status_code == 422


def test_invalid_leave_type():
    payload = valid_request()
    payload["leave_type"] = "maternity"

    response = client.post(f"{BASE_URL}/tools/check-leave-eligibility", json=payload)

    assert response.status_code == 422


def test_unknown_employee():
    payload = valid_request()
    payload["employee_id"] = "EMP-9999"

    response = client.post(f"{BASE_URL}/tools/check-leave-eligibility", json=payload)

    assert response.status_code == 404
    assert "Employee not found" in response.json()["detail"]


def test_unknown_country():
    response = client.get(f"{BASE_URL}/resources/leave-policies/US")

    assert response.status_code == 404


def test_response_metadata():
    response = client.get(f"{BASE_URL}/resources/leave-policies/IN")

    assert response.status_code == 200

    body = response.json()

    assert "request_id" in body["metadata"]
    assert "timestamp" in body["metadata"]
    assert body["metadata"]["api_version"] == "0.1.0"
    assert len(body["warnings"]) > 0
