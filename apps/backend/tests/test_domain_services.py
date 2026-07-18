from __future__ import annotations

import uuid

import pytest

from fintra_backend.contracts.enums import DecisionType, ThesisStatus, VoteType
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
    MeetingMessageRepository,
    MeetingParticipantRepository,
    MeetingRepository,
    ThesisRepository,
    ThesisVersionRepository,
    VoteRepository,
)
from fintra_backend.db.session import create_engine, create_session_factory
from fintra_backend.domain.services import (
    DecisionService,
    DomainRuleViolation,
    MeetingService,
    ThesisService,
    VoteService,
)
from fintra_backend.domain.types import MeetingStatus


def test_thesis_service_rejects_invalid_transition() -> None:
    thesis_service, _, _, _, _, _, _, _, thesis = _build_services()

    with pytest.raises(DomainRuleViolation):
        thesis_service.transition_status(thesis, ThesisStatus.ACTIVE)


def test_meeting_service_only_allows_portfolio_manager_to_close() -> None:
    _, meeting_service, _, _, _, _, _, meeting, _ = _build_services()
    started_meeting = meeting_service.start_meeting(meeting)

    with pytest.raises(DomainRuleViolation):
        meeting_service.close_meeting(started_meeting, actor_role="Risk Officer")


def test_vote_service_preserves_advisory_vote_type() -> None:
    _, _, vote_service, _, _, _, agent_id, meeting, _ = _build_services()
    meeting_id = meeting.id

    vote = vote_service.cast_vote(
        meeting_id=meeting_id,
        agent_id=agent_id,
        vote=VoteType.STRONG_BUY,
        confidence=88,
    )

    assert vote.vote is VoteType.STRONG_BUY
    assert vote.confidence == 88


def test_decision_service_enforces_pm_authority_and_updates_thesis_and_meeting() -> None:
    thesis_service, meeting_service, _, decision_service, _, meeting_repository, _, meeting, thesis = _build_services()
    active_meeting = meeting_service.start_meeting(meeting)
    thesis_in_review = thesis_service.transition_status(thesis, ThesisStatus.RESEARCHING)
    thesis_in_review = thesis_service.transition_status(thesis_in_review, ThesisStatus.UNDER_REVIEW)

    decision = decision_service.create_final_decision(
        meeting=active_meeting,
        thesis=thesis_in_review,
        actor_role="Portfolio Manager",
        decision_type=DecisionType.BUY,
        confidence=84,
        rationale="Proceed with conviction.",
    )

    stored_meeting = meeting_repository.get(active_meeting.id)
    stored_thesis = thesis_service.thesis_repository.get(thesis.id)

    assert decision.action is DecisionType.BUY
    assert stored_meeting is not None and stored_meeting.status is MeetingStatus.COMPLETED
    assert stored_thesis is not None and stored_thesis.status is ThesisStatus.ACTIVE


def _build_services() -> tuple[
    ThesisService,
    MeetingService,
    VoteService,
    DecisionService,
    ThesisRepository,
    MeetingRepository,
    uuid.UUID,
    MeetingModel,
    ThesisModel,
]:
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
        thesis = ThesisModel(
            id=uuid.uuid4(),
            portfolio_id=portfolio.id,
            status=ThesisStatus.DISCOVERED,
            current_version=1,
        )
        meeting = MeetingModel(
            id=uuid.uuid4(),
            constitution_id=constitution.id,
            portfolio_id=portfolio.id,
            meeting_type="opportunity",
            trigger_type="manual",
            status=MeetingStatus.CREATED,
        )
        session.add_all([portfolio, constitution, agent, thesis, meeting])
        session.commit()
        agent_id = agent.id
        meeting_id = meeting.id
        thesis_id = thesis.id

    thesis_repository = ThesisRepository(session_factory)
    meeting_repository = MeetingRepository(session_factory)
    vote_repository = VoteRepository(session_factory)
    decision_repository = DecisionRepository(session_factory)

    thesis_service = ThesisService(thesis_repository, ThesisVersionRepository(session_factory))
    meeting_service = MeetingService(
        meeting_repository,
        MeetingParticipantRepository(session_factory),
        MeetingMessageRepository(session_factory),
    )
    vote_service = VoteService(vote_repository)
    decision_service = DecisionService(decision_repository, thesis_service, meeting_service)

    loaded_meeting = meeting_repository.get(meeting_id)
    loaded_thesis = thesis_repository.get(thesis_id)
    assert loaded_meeting is not None
    assert loaded_thesis is not None

    return (
        thesis_service,
        meeting_service,
        vote_service,
        decision_service,
        thesis_repository,
        meeting_repository,
        agent_id,
        loaded_meeting,
        loaded_thesis,
    )
