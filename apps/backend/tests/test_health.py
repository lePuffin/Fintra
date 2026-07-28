from fastapi.testclient import TestClient

from fintra_backend.app import app


def test_healthcheck_returns_ok() -> None:
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "fintra-backend"


def test_readiness_checks_database_connectivity() -> None:
    client = TestClient(app)

    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_version_reports_service_metadata() -> None:
    client = TestClient(app)

    response = client.get("/version")

    assert response.status_code == 200
    body = response.json()
    assert body["service"] == "fintra-backend"
    assert "version" in body
    assert "environment" in body


def test_services_lists_bounded_contexts() -> None:
    client = TestClient(app)

    response = client.get("/services")

    assert response.status_code == 200
    names = {service["name"] for service in response.json()["services"]}
    assert {"research", "memory", "tool_gateway", "meetings"}.issubset(names)