from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from fintra_backend.api import create_application_state, create_router
from fintra_backend.contracts.enums import ThesisStatus
from fintra_backend.db.base import Base
from fintra_backend.db.models import AgentModel, ConstitutionModel, PortfolioModel
from fintra_backend.db.session import create_engine, create_session_factory


def test_api_vertical_slice_supports_thesis_meeting_vote_and_decision_flow() -> None:
    app, session_factory = _build_test_app("api-slice.db")
    with session_factory() as session:
        portfolio_id = uuid.uuid4()
        constitution_id = uuid.uuid4()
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

    client = TestClient(app)

    thesis_response = client.post("/api/v1/theses", json={"portfolio_id": str(portfolio_id)})
    assert thesis_response.status_code == 200
    thesis_id = thesis_response.json()["id"]
    assert thesis_response.json()["status"] == ThesisStatus.DISCOVERED.value

    meeting_response = client.post(
        "/api/v1/meetings",
        json={
            "constitution_id": str(constitution_id),
            "portfolio_id": str(portfolio_id),
            "meeting_type": "opportunity",
            "trigger_type": "manual",
        },
    )
    assert meeting_response.status_code == 200
    meeting_id = meeting_response.json()["id"]

    decision_response = client.post(
        f"/api/v1/meetings/{meeting_id}/decision",
        json={
            "thesis_id": thesis_id,
            "actor_role": "Portfolio Manager",
            "decision_type": "DROP",
            "confidence": 81,
            "rationale": "Reject the thesis.",
            "position_size": None,
        },
    )
    assert decision_response.status_code == 200
    assert decision_response.json()["decision_type"] == "DROP"
    assert decision_response.json()["resulting_thesis_status"] == "REJECTED"


def test_websocket_receives_vote_and_decision_events() -> None:
    app, session_factory = _build_test_app("api-ws.db")
    with session_factory() as session:
        portfolio_id = uuid.uuid4()
        constitution_id = uuid.uuid4()
        agent_id = uuid.uuid4()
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

    client = TestClient(app)
    thesis_id = client.post("/api/v1/theses", json={"portfolio_id": str(portfolio_id)}).json()["id"]
    meeting_id = client.post(
        "/api/v1/meetings",
        json={
            "constitution_id": str(constitution_id),
            "portfolio_id": str(portfolio_id),
            "meeting_type": "opportunity",
            "trigger_type": "manual",
        },
    ).json()["id"]

    with client.websocket_connect("/api/v1/ws") as websocket:
        client.post(
            f"/api/v1/meetings/{meeting_id}/votes",
            json={"agent_id": str(agent_id), "vote": "buy", "confidence": 70},
        )
        vote_event = websocket.receive_json()
        assert vote_event["event_name"] == "VoteUpdated"

        client.post(
            f"/api/v1/meetings/{meeting_id}/decision",
            json={
                "thesis_id": thesis_id,
                "actor_role": "Portfolio Manager",
                "decision_type": "DROP",
                "confidence": 80,
                "rationale": "Close the meeting.",
                "position_size": None,
            },
        )
        decision_event = websocket.receive_json()
        assert decision_event["event_name"] == "DecisionCreated"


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
    state.thesis_repository._session_factory = session_factory
    state.meeting_repository._session_factory = session_factory
    state.vote_repository._session_factory = session_factory
    state.decision_repository._session_factory = session_factory

    app = FastAPI()
    app.include_router(create_router(state))
    return app, session_factory