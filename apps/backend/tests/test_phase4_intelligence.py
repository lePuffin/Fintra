from __future__ import annotations

import uuid
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine as sa_create_engine
from sqlalchemy import inspect

from fintra_backend.api import create_application_state, create_router
from fintra_backend.contracts.enums import ThesisStatus
from fintra_backend.db.base import Base
from fintra_backend.db.models import (
    AgentModel,
    ConstitutionModel,
    MeetingModel,
    PortfolioModel,
    ThesisModel,
)
from fintra_backend.db.repositories import (
    DecisionRepository,
    EventRepository,
    FactGraphEdgeRepository,
    KnowledgeEntryRepository,
    MeetingMessageRepository,
    MeetingParticipantRepository,
    MeetingRepository,
    ThesisMemoryRepository,
    ThesisRepository,
    ThesisVersionRepository,
    VoteRepository,
)
from fintra_backend.db.session import create_engine, create_session_factory
from fintra_backend.domain.eventing import EventPublisher
from fintra_backend.domain.memory import MemoryService
from fintra_backend.domain.observability import ObservabilityService
from fintra_backend.domain.reporting import ReportService
from fintra_backend.domain.runtime import (
    ChairmanRuntimeStub,
    DeterministicRoleRuntime,
    MeetingRuntimeStub,
)
from fintra_backend.domain.services import (
    DecisionService,
    MeetingService,
    ThesisService,
    VoteService,
)
from fintra_backend.domain.types import MemoryCategory, MemoryScope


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


def test_alembic_upgrade_applies_intelligence_revision(tmp_path: Path) -> None:
    database_path = tmp_path / "intelligence.db"
    config = Config("alembic.ini")
    config.set_main_option("script_location", "migrations")
    config.set_main_option("sqlalchemy.url", f"sqlite:///{database_path}")

    command.upgrade(config, "head")

    inspector = inspect(sa_create_engine(f"sqlite:///{database_path}"))
    table_names = set(inspector.get_table_names())

    assert {
        "sources",
        "documents",
        "facts",
        "ideas",
        "knowledge_entries",
        "thesis_memory",
        "fact_graph_edges",
        "tool_permissions",
        "tool_invocations",
    }.issubset(table_names)


def test_research_lead_promotes_to_thesis_with_linkage() -> None:
    app, session_factory = _build_test_app("phase4-research.db")
    portfolio_id = uuid.uuid4()
    with session_factory() as session:
        session.add(PortfolioModel(id=portfolio_id, name="Main"))
        session.commit()

    client = TestClient(app)

    ingest = client.post(
        "/api/v1/research/sources",
        json={
            "source_type": "sec_filing",
            "title": "10-K FY24",
            "content": "Revenue grew 30% year over year.",
        },
    )
    assert ingest.status_code == 200
    source_id = ingest.json()["source"]["id"]
    assert ingest.json()["source"]["trust_score"] == 100

    fact = client.post(
        "/api/v1/research/facts",
        json={
            "source_id": source_id,
            "fact_text": "Revenue grew 30%.",
            "category": "financial",
            "extraction_confidence": 80,
        },
    )
    assert fact.status_code == 200
    assert fact.json()["confidence"] >= 80

    lead = client.post(
        "/api/v1/research/leads",
        json={
            "source_type": "sec_filing",
            "title": "Growth compounder",
            "description": "Strong revenue growth signal.",
            "source_quality": 90,
            "novelty": 80,
            "impact": 85,
            "relevance": 80,
            "cross_confirmation": 70,
        },
    )
    assert lead.status_code == 200
    idea_id = lead.json()["id"]

    screened = client.post(f"/api/v1/research/leads/{idea_id}/screen", json={})
    assert screened.status_code == 200
    assert screened.json()["status"] == "PROMOTED"

    promoted = client.post(
        f"/api/v1/research/leads/{idea_id}/promote",
        json={"portfolio_id": str(portfolio_id)},
    )
    assert promoted.status_code == 200
    thesis_id = promoted.json()["id"]

    leads = client.get("/api/v1/research/leads").json()
    linked = next(item for item in leads if item["id"] == idea_id)
    assert linked["thesis_id"] == thesis_id


def test_memory_retrieval_enriches_runtime_context() -> None:
    session_factory = create_session_factory("sqlite:///:memory:")
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory.configure(bind=engine)

    portfolio_id = uuid.uuid4()
    constitution_id = uuid.uuid4()
    thesis_id = uuid.uuid4()
    meeting_id = uuid.uuid4()
    participant_ids = {
        "Research Lead": uuid.uuid4(),
        "Evaluation Lead": uuid.uuid4(),
        "Risk Officer": uuid.uuid4(),
        "Portfolio Manager": uuid.uuid4(),
    }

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
                ThesisModel(id=thesis_id, portfolio_id=portfolio_id, status=ThesisStatus.UNDER_REVIEW),
                MeetingModel(
                    id=meeting_id,
                    constitution_id=constitution_id,
                    portfolio_id=portfolio_id,
                    meeting_type="opportunity",
                    trigger_type="manual",
                ),
            ]
        )
        for agent_id in participant_ids.values():
            session.add(AgentModel(id=agent_id, name="Agent"))
        session.commit()

    event_publisher = EventPublisher(EventRepository(session_factory))
    memory_service = MemoryService(
        knowledge_repository=KnowledgeEntryRepository(session_factory),
        thesis_memory_repository=ThesisMemoryRepository(session_factory),
        fact_graph_repository=FactGraphEdgeRepository(session_factory),
        event_publisher=event_publisher,
    )
    memory_service.record_memory(
        scope=MemoryScope.WORKING,
        category=MemoryCategory.OBSERVATION,
        title="Prior conviction on the name",
        content="Team liked the moat.",
        creator="Research Lead",
        importance=90,
        confidence=80,
        meeting_id=meeting_id,
    )

    thesis_repository = ThesisRepository(session_factory)
    meeting_repository = MeetingRepository(session_factory)
    thesis_service = ThesisService(thesis_repository, ThesisVersionRepository(session_factory))
    meeting_service = MeetingService(
        meeting_repository,
        MeetingParticipantRepository(session_factory),
        MeetingMessageRepository(session_factory),
    )
    runtime = MeetingRuntimeStub(
        chairman=ChairmanRuntimeStub(),
        runtime=DeterministicRoleRuntime(),
        vote_service=VoteService(VoteRepository(session_factory)),
        decision_service=DecisionService(
            DecisionRepository(session_factory), thesis_service, meeting_service
        ),
        event_publisher=event_publisher,
        meeting_service=meeting_service,
        report_service=ReportService(__import__(
            "fintra_backend.db.repositories", fromlist=["ReportRepository"]
        ).ReportRepository(session_factory)),
        observability_service=ObservabilityService(
            __import__("fintra_backend.db.repositories", fromlist=["ToolTraceRepository"]).ToolTraceRepository(session_factory),
            __import__("fintra_backend.db.repositories", fromlist=["AgentCostRepository"]).AgentCostRepository(session_factory),
            __import__("fintra_backend.db.repositories", fromlist=["MeetingCostRepository"]).MeetingCostRepository(session_factory),
        ),
        memory_service=memory_service,
    )

    meeting = meeting_repository.get(meeting_id)
    thesis = thesis_repository.get(thesis_id)
    assert meeting is not None and thesis is not None

    meeting = meeting_service.start_meeting(meeting)

    result = runtime.run_meeting(
        meeting=meeting,
        thesis=thesis,
        participant_ids=participant_ids,
    )

    combined = " ".join(message.content for message in result.messages)
    assert "Prior conviction on the name" in combined

    thesis_memory = ThesisMemoryRepository(session_factory).list_for_thesis(thesis_id)
    assert any(entry.memory_type == "decision" for entry in thesis_memory)


def test_tool_gateway_enforces_permissions_and_audits() -> None:
    app, session_factory = _build_test_app("phase4-tools.db")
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

    client = TestClient(app)

    meeting_id = client.post(
        "/api/v1/meetings",
        json={
            "constitution_id": str(constitution_id),
            "portfolio_id": str(portfolio_id),
            "meeting_type": "opportunity",
            "trigger_type": "manual",
        },
    ).json()["id"]

    allowed = client.post(
        "/api/v1/tools/invoke",
        json={
            "role": "Research Lead",
            "tool_name": "news_search",
            "request": {"query": "acme"},
            "meeting_id": meeting_id,
        },
    )
    assert allowed.status_code == 200
    assert allowed.json()["invocation"]["status"] == "success"

    denied = client.post(
        "/api/v1/tools/invoke",
        json={
            "role": "Research Lead",
            "tool_name": "quant_valuation",
            "request": {},
        },
    )
    assert denied.status_code == 403

    audit = client.get(f"/api/v1/meetings/{meeting_id}/tools").json()
    assert len(audit) == 1
    assert audit[0]["tool_name"] == "news_search"


@pytest.mark.parametrize("threshold", [95])
def test_low_score_lead_is_not_promoted(threshold: int) -> None:
    app, session_factory = _build_test_app("phase4-screen.db")
    client = TestClient(app)
    idea_id = client.post(
        "/api/v1/research/leads",
        json={
            "source_type": "social_media",
            "title": "Weak signal",
            "description": "Unconfirmed rumor.",
            "source_quality": 20,
            "novelty": 20,
            "impact": 20,
            "relevance": 20,
            "cross_confirmation": 10,
        },
    ).json()["id"]

    screened = client.post(
        f"/api/v1/research/leads/{idea_id}/screen",
        json={"promotion_threshold": threshold},
    )
    assert screened.status_code == 200
    assert screened.json()["status"] != "PROMOTED"
