from __future__ import annotations

import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from fintra_backend.app import create_app
from fintra_backend.contracts.events import (
    CONTRACTS_VERSION,
    ApiEventName,
    WebSocketTopic,
)
from fintra_backend.db.base import Base
from fintra_backend.db.models import ConstitutionModel, PortfolioModel
from fintra_backend.db.session import create_engine, create_session_factory
from fintra_backend.foundation.settings import Settings


def _build_app(database_name: str) -> tuple[TestClient, uuid.UUID, uuid.UUID]:
    database_path = Path(".pytest-cache") / database_name
    database_path.parent.mkdir(parents=True, exist_ok=True)
    if database_path.exists():
        database_path.unlink()
    database_url = f"sqlite:///{database_path}"

    session_factory = create_session_factory(database_url)
    engine = create_engine(database_url)
    Base.metadata.create_all(engine)
    session_factory.configure(bind=engine)

    portfolio_id = uuid.uuid4()
    constitution_id = uuid.uuid4()
    with session_factory() as session:
        session.add_all(
            [
                PortfolioModel(id=portfolio_id, name="Main"),
                ConstitutionModel(
                    id=constitution_id,
                    version="v1",
                    markdown_content="# Constitution",
                    active=True,
                ),
            ]
        )
        session.commit()

    settings = Settings(database_url=database_url)
    app = create_app(settings=settings)
    return TestClient(app), portfolio_id, constitution_id


def test_end_to_end_composed_flow_across_all_services() -> None:
    client, portfolio_id, constitution_id = _build_app("phase5-e2e.db")

    # Lifecycle endpoints
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/ready").json() == {"status": "ready"}
    service_names = {s["name"] for s in client.get("/services").json()["services"]}
    assert {"research", "memory", "tool_gateway", "meetings"}.issubset(service_names)

    # Research -> lead -> thesis
    source_id = client.post(
        "/api/v1/research/sources",
        json={"source_type": "sec_filing", "title": "10-K", "content": "Revenue up 30%."},
    ).json()["source"]["id"]
    client.post(
        "/api/v1/research/facts",
        json={
            "source_id": source_id,
            "fact_text": "Revenue up 30%.",
            "category": "financial",
            "extraction_confidence": 85,
        },
    )
    idea_id = client.post(
        "/api/v1/research/leads",
        json={
            "source_type": "sec_filing",
            "title": "Compounder",
            "description": "Growth signal.",
            "source_quality": 90,
            "novelty": 80,
            "impact": 85,
            "relevance": 80,
            "cross_confirmation": 70,
        },
    ).json()["id"]
    client.post(f"/api/v1/research/leads/{idea_id}/screen", json={})
    thesis_id = client.post(
        f"/api/v1/research/leads/{idea_id}/promote",
        json={"portfolio_id": str(portfolio_id)},
    ).json()["id"]

    # Meeting -> tool -> vote -> decision -> report
    meeting_id = client.post(
        "/api/v1/meetings",
        json={
            "constitution_id": str(constitution_id),
            "portfolio_id": str(portfolio_id),
            "meeting_type": "opportunity",
            "trigger_type": "manual",
        },
    ).json()["id"]

    tool = client.post(
        "/api/v1/tools/invoke",
        json={
            "role": "Research Lead",
            "tool_name": "news_search",
            "request": {"query": "compounder"},
            "meeting_id": meeting_id,
        },
    )
    assert tool.status_code == 200

    client.post(
        "/api/v1/memory/knowledge",
        json={
            "category": "observation",
            "title": "Conviction",
            "content": "Strong moat.",
            "creator": "Research Lead",
        },
    )

    decision = client.post(
        f"/api/v1/meetings/{meeting_id}/decision",
        json={
            "thesis_id": thesis_id,
            "actor_role": "Portfolio Manager",
            "decision_type": "DROP",
            "confidence": 80,
            "rationale": "Close out.",
            "position_size": None,
        },
    )
    assert decision.status_code == 200

    report = client.get(f"/api/v1/meetings/{meeting_id}/report")
    assert report.status_code == 200

    audit = client.get(f"/api/v1/meetings/{meeting_id}/tools").json()
    assert len(audit) == 1

    # Metrics reflect traffic
    metrics = client.get("/metrics")
    assert metrics.status_code == 200
    assert "http_requests_total{" in metrics.text


def test_failure_mode_policy_rejection_returns_forbidden() -> None:
    client, _portfolio_id, _constitution_id = _build_app("phase5-failure.db")

    denied = client.post(
        "/api/v1/tools/invoke",
        json={"role": "Research Lead", "tool_name": "quant_valuation", "request": {}},
    )
    assert denied.status_code == 403


def test_failure_mode_unknown_tool_is_rejected() -> None:
    client, _portfolio_id, _constitution_id = _build_app("phase5-unknown-tool.db")

    # Portfolio Manager is permitted for quant_valuation but a bogus tool has no adapter.
    response = client.post(
        "/api/v1/tools/invoke",
        json={"role": "Portfolio Manager", "tool_name": "nonexistent_tool", "request": {}},
    )
    assert response.status_code in {403, 422}


def test_contract_surface_is_frozen_for_release_candidate() -> None:
    assert CONTRACTS_VERSION == "1.0.0-rc1"

    assert {topic.value for topic in WebSocketTopic} == {
        "ws.meeting_message",
        "ws.vote_update",
        "ws.agent_status",
        "ws.tool_activity",
        "ws.cost_update",
        "ws.meeting_complete",
        "ws.research_activity",
    }

    # Newer intelligence + tool events must remain part of the frozen surface.
    api_event_values = {event.value for event in ApiEventName}
    assert {
        "ResearchIngested",
        "FactExtracted",
        "LeadCreated",
        "MemoryRecorded",
        "ToolInvoked",
        "DecisionCreated",
        "OrderSubmitted",
        "OrderRejected",
    }.issubset(api_event_values)


@pytest.mark.parametrize(
    "path",
    ["/health", "/ready", "/version", "/services", "/metrics"],
)
def test_operational_endpoints_are_available(path: str) -> None:
    client, _portfolio_id, _constitution_id = _build_app("phase5-ops.db")
    assert client.get(path).status_code == 200
