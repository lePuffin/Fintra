from __future__ import annotations

import uuid

from fintra_backend.contracts.enums import DecisionType, ThesisStatus, VoteType
from fintra_backend.db.base import Base
from fintra_backend.db.models import (
    AgentModel,
    ConstitutionModel,
    EventModel,
    MeetingDecisionModel,
    MeetingModel,
    MeetingVoteModel,
    PortfolioModel,
    ThesisModel,
)
from fintra_backend.db.repositories import (
    DecisionRepository,
    EventRepository,
    MeetingRepository,
    ThesisRepository,
    VoteRepository,
)
from fintra_backend.db.session import create_engine, create_session_factory
from fintra_backend.domain.types import MeetingStatus


def test_first_slice_repositories_support_create_read_and_list_flows() -> None:
    session_factory = create_session_factory("sqlite:///:memory:")
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory.configure(bind=engine)

    with session_factory() as session:
        portfolio = PortfolioModel(id=uuid.uuid4(), name="Main")
        constitution = ConstitutionModel(
            id=uuid.uuid4(),
            version="v1",
            markdown_content="# Constitution",
            active=True,
        )
        agent = AgentModel(id=uuid.uuid4(), name="Portfolio Manager")
        session.add_all([portfolio, constitution, agent])
        session.commit()
        portfolio_id = portfolio.id
        constitution_id = constitution.id
        agent_id = agent.id

    thesis_repository = ThesisRepository(session_factory)
    meeting_repository = MeetingRepository(session_factory)
    vote_repository = VoteRepository(session_factory)
    decision_repository = DecisionRepository(session_factory)
    event_repository = EventRepository(session_factory)

    thesis = thesis_repository.create(
        ThesisModel(
            id=uuid.uuid4(),
            portfolio_id=portfolio_id,
            status=ThesisStatus.DISCOVERED,
            current_version=1,
        )
    )
    assert thesis_repository.get(thesis.id) is not None
    assert len(thesis_repository.list_all()) == 1

    meeting = meeting_repository.create(
        MeetingModel(
            id=uuid.uuid4(),
            constitution_id=constitution_id,
            portfolio_id=portfolio_id,
            meeting_type="opportunity",
            trigger_type="manual",
            status=MeetingStatus.CREATED,
        )
    )
    assert meeting_repository.get(meeting.id) is not None
    assert len(meeting_repository.list_all()) == 1

    vote = vote_repository.create(
        MeetingVoteModel(
            id=uuid.uuid4(),
            meeting_id=meeting.id,
            agent_id=agent_id,
            vote=VoteType.BUY,
            confidence=72,
        )
    )
    assert vote.meeting_id == meeting.id
    assert len(vote_repository.list_for_meeting(meeting.id)) == 1

    decision = decision_repository.create(
        MeetingDecisionModel(
            id=uuid.uuid4(),
            meeting_id=meeting.id,
            action=DecisionType.BUY,
            confidence=81,
            position_size=None,
            rationale="Proceed with long position.",
        )
    )
    assert decision.action is DecisionType.BUY
    assert len(decision_repository.list_for_meeting(meeting.id)) == 1

    event = event_repository.append(
        EventModel(
            id=uuid.uuid4(),
            event_type="meeting.decision_created",
            aggregate_type="meeting",
            aggregate_id=meeting.id,
            payload_jsonb={"decision_type": "BUY"},
        )
    )
    assert event.aggregate_id == meeting.id
    assert len(event_repository.list_for_aggregate(meeting.id)) == 1