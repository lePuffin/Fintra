from __future__ import annotations

from fastapi.testclient import TestClient

from fintra_backend.app import app
from fintra_backend.foundation.telemetry import MetricsRegistry


def test_metrics_endpoint_emits_prometheus_format() -> None:
    client = TestClient(app)

    client.get("/health")
    response = client.get("/metrics")

    assert response.status_code == 200
    body = response.text
    assert "# TYPE http_requests_total counter" in body
    assert "http_requests_total{" in body


def test_request_id_header_is_propagated() -> None:
    client = TestClient(app)

    response = client.get("/health")

    assert "X-Request-ID" in response.headers
    assert response.headers["X-Request-ID"]


def test_provided_request_id_is_echoed() -> None:
    client = TestClient(app)

    response = client.get("/health", headers={"X-Request-ID": "trace-123"})

    assert response.headers["X-Request-ID"] == "trace-123"


def test_metrics_registry_accumulates_counts() -> None:
    registry = MetricsRegistry()
    registry.observe_request("GET", "/health", 200, 0.01)
    registry.observe_request("GET", "/health", 200, 0.02)

    rendered = registry.render()

    assert 'http_requests_total{method="GET",path="/health",status="200"} 2' in rendered
    assert 'http_request_duration_seconds_count{method="GET",path="/health"} 2' in rendered
