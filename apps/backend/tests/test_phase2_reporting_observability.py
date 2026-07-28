from __future__ import annotations

import uuid
from decimal import Decimal
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from fintra_backend.api import create_application_state, create_router
from fintra_backend.db.base import Base
from fintra_backend.db.models import (
    AgentModel,
    BrokerAccountModel,
    ConstitutionModel,
    PortfolioModel,
    SecurityModel,
)
from fintra_backend.db.session import create_engine, create_session_factory


def _build_test_app(database_name: str) -> tuple[FastAPI, object]:
    database_path = Path(".pytest-cache") / database_name
    database_path.parent.mkdir(parents=True, exist_ok=True)
    if database_path.exists():
        database_path.unlink()
    database_url = f"sqlite:///{database_path}"
    session_factory = create_session_factory(database_url)
    engine = create_engine(database_url)
    Base.metadata.create_all(engine)
    session_factory.configure(bind=engine)

    state = create_application_state(database_url)
    app = FastAPI()
    app.include_router(create_router(state))
    return app, session_factory


def _seed_reference_data(session_factory: object) -> dict[str, uuid.UUID]:
    portfolio_id = uuid.uuid4()
    constitution_id = uuid.uuid4()
    agent_id = uuid.uuid4()
    with session_factory() as session:  # type: ignore[operator]
        session.add_all(
            [
                PortfolioModel(id=portfolio_id, name="Main"),
                ConstitutionModel(
                    id=constitution_id,
                    version="v1",
                    markdown_content="# Constitution",
                    active=True,
                ),
                AgentModel(id=agent_id, name="Research Lead"),
            ]
        )
        session.commit()
    return {
        "portfolio_id": portfolio_id,
        "constitution_id": constitution_id,
        "agent_id": agent_id,
    }


def test_report_is_generated_and_retrievable_after_decision() -> None:
    app, session_factory = _build_test_app("phase2-reports.db")
    refs = _seed_reference_data(session_factory)
    client = TestClient(app)

    thesis_id = client.post(
        "/api/v1/theses", json={"portfolio_id": str(refs["portfolio_id"])}
    ).json()["id"]
    meeting_id = client.post(
        "/api/v1/meetings",
        json={
            "constitution_id": str(refs["constitution_id"]),
            "portfolio_id": str(refs["portfolio_id"]),
            "meeting_type": "opportunity",
            "trigger_type": "manual",
        },
    ).json()["id"]

    client.post(
        f"/api/v1/meetings/{meeting_id}/votes",
        json={"agent_id": str(refs["agent_id"]), "vote": "buy", "confidence": 72},
    )
    client.post(
        f"/api/v1/meetings/{meeting_id}/decision",
        json={
            "thesis_id": thesis_id,
            "actor_role": "Portfolio Manager",
            "decision_type": "DROP",
            "confidence": 80,
            "rationale": "Reject the thesis.",
            "position_size": None,
        },
    )

    report_response = client.get(f"/api/v1/meetings/{meeting_id}/report")
    assert report_response.status_code == 200
    report_body = report_response.json()
    assert report_body["current_version"] == 1
    report_id = report_body["id"]

    versions_response = client.get(f"/api/v1/reports/{report_id}/versions")
    assert versions_response.status_code == 200
    versions = versions_response.json()
    assert len(versions) == 1
    assert "DROP" in versions[0]["markdown_content"]
    assert versions[0]["json_content"]["decision"]["decision_type"] == "DROP"

    version_response = client.get(f"/api/v1/reports/{report_id}/versions/1")
    assert version_response.status_code == 200
    assert version_response.json()["version_number"] == 1

    reports_list = client.get("/api/v1/reports")
    assert reports_list.status_code == 200
    assert len(reports_list.json()) == 1


def test_meeting_history_reconstructs_messages_votes_and_decision() -> None:
    app, session_factory = _build_test_app("phase2-history.db")
    refs = _seed_reference_data(session_factory)
    client = TestClient(app)

    thesis_id = client.post(
        "/api/v1/theses", json={"portfolio_id": str(refs["portfolio_id"])}
    ).json()["id"]
    meeting_id = client.post(
        "/api/v1/meetings",
        json={
            "constitution_id": str(refs["constitution_id"]),
            "portfolio_id": str(refs["portfolio_id"]),
            "meeting_type": "opportunity",
            "trigger_type": "manual",
        },
    ).json()["id"]

    client.post(
        f"/api/v1/meetings/{meeting_id}/votes",
        json={"agent_id": str(refs["agent_id"]), "vote": "sell", "confidence": 55},
    )
    client.post(
        f"/api/v1/meetings/{meeting_id}/decision",
        json={
            "thesis_id": thesis_id,
            "actor_role": "Portfolio Manager",
            "decision_type": "DROP",
            "confidence": 77,
            "rationale": "Close the meeting.",
            "position_size": None,
        },
    )

    history = client.get(f"/api/v1/meetings/{meeting_id}/history")
    assert history.status_code == 200
    entry_types = {entry["entry_type"] for entry in history.json()}
    assert "vote" in entry_types
    assert "decision" in entry_types


def test_portfolio_read_models_expose_positions_and_exposure() -> None:
    app, session_factory = _build_test_app("phase2-portfolio.db")
    refs = _seed_reference_data(session_factory)

    from fintra_backend.contracts.enums import ThesisStatus
    from fintra_backend.db.models import PositionModel, ThesisModel
    from fintra_backend.domain.types import PositionDirection, PositionStatus

    thesis_id = uuid.uuid4()
    security_id = uuid.uuid4()
    position_id = uuid.uuid4()
    with session_factory() as session:  # type: ignore[operator]
        session.add_all(
            [
                SecurityModel(id=security_id, ticker="AAA", name="Alpha"),
                BrokerAccountModel(
                    id=uuid.uuid4(),
                    portfolio_id=refs["portfolio_id"],
                    name="Primary",
                ),
                ThesisModel(
                    id=thesis_id,
                    portfolio_id=refs["portfolio_id"],
                    status=ThesisStatus.ACTIVE,
                    current_version=1,
                ),
                PositionModel(
                    id=position_id,
                    portfolio_id=refs["portfolio_id"],
                    thesis_id=thesis_id,
                    security_id=security_id,
                    direction=PositionDirection.LONG,
                    status=PositionStatus.OPEN,
                ),
            ]
        )
        session.commit()

    client = TestClient(app)

    positions_response = client.get(
        f"/api/v1/portfolios/{refs['portfolio_id']}/positions"
    )
    assert positions_response.status_code == 200
    positions = positions_response.json()
    assert len(positions) == 1
    assert positions[0]["direction"] == "long"

    exposure_response = client.get(
        f"/api/v1/portfolios/{refs['portfolio_id']}/exposure"
    )
    assert exposure_response.status_code == 200
    exposure = exposure_response.json()
    assert exposure["total_positions"] == 1
    assert exposure["open_positions"] == 1


def test_observability_service_aggregates_costs_and_traces() -> None:
    from fintra_backend.db.repositories import (
        AgentCostRepository,
        MeetingCostRepository,
        ToolTraceRepository,
    )
    from fintra_backend.domain.observability import ObservabilityService

    session_factory = create_session_factory("sqlite:///:memory:")
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory.configure(bind=engine)

    meeting_id = uuid.uuid4()
    agent_a = uuid.uuid4()
    agent_b = uuid.uuid4()

    service = ObservabilityService(
        ToolTraceRepository(session_factory),
        AgentCostRepository(session_factory),
        MeetingCostRepository(session_factory),
    )

    service.record_tool_trace(meeting_id=meeting_id, agent_id=agent_a, tool_name="search")
    service.record_agent_cost(
        meeting_id=meeting_id,
        agent_id=agent_a,
        model_name="gpt",
        model_version="1",
        input_tokens=100,
        output_tokens=50,
        cost=Decimal("0.10"),
        duration_ms=1200,
    )
    service.record_agent_cost(
        meeting_id=meeting_id,
        agent_id=agent_b,
        model_name="gpt",
        model_version="1",
        input_tokens=200,
        output_tokens=80,
        cost=Decimal("0.25"),
        duration_ms=1500,
    )

    assert service.meeting_cost(meeting_id) == Decimal("0.35")
    by_agent = service.cost_by_agent(meeting_id)
    assert by_agent[agent_a] == Decimal("0.10")
    assert by_agent[agent_b] == Decimal("0.25")
    assert len(service.tool_traces(meeting_id)) == 1
