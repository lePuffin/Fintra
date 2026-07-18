from __future__ import annotations

import uuid

import pytest

from fintra_backend.contracts.enums import DecisionType, ThesisStatus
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
    MeetingMessageRepository,
    MeetingParticipantRepository,
    MeetingRepository,
    ThesisRepository,
    ThesisVersionRepository,
    VoteRepository,
)
from fintra_backend.db.session import create_engine, create_session_factory
from fintra_backend.domain.eventing import EventPublisher
from fintra_backend.domain.runtime import (
    ChairmanRuntimeStub,
    DeterministicRoleRuntime,
    MeetingRuntimeStub,
)
from fintra_backend.domain.services import (
    DecisionService,
    DomainRuleViolation,
    MeetingService,
    ThesisService,
    VoteService,
)
from fintra_backend.domain.types import MeetingStatus


def test_runtime_stub_completes_meeting_without_llm_dependency() -> None:
    runtime, meeting, thesis, participant_ids, meeting_repository, thesis_repository = _build_runtime_stub()

    result = runtime.run_meeting(
        meeting=meeting,
        thesis=thesis,
        participant_ids=participant_ids,
    )

    stored_meeting = meeting_repository.get(meeting.id)
    stored_thesis = thesis_repository.get(thesis.id)

    assert len(result.messages) >= 5
    assert result.decision_type is DecisionType.BUY
    assert stored_meeting is not None and stored_meeting.status is MeetingStatus.COMPLETED
    assert stored_thesis is not None and stored_thesis.status is ThesisStatus.ACTIVE


def test_chairman_stub_cannot_execute_or_close_meeting() -> None:
    runtime, *_ = _build_runtime_stub()

    with pytest.raises(DomainRuleViolation):
        runtime.enforce_chairman_non_execution("Chairman Agent")


def _build_runtime_stub() -> tuple[
    MeetingRuntimeStub,
    MeetingModel,
    ThesisModel,
    dict[str, uuid.UUID],
    MeetingRepository,
    ThesisRepository,
]:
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
                ThesisModel(
                    id=thesis_id,
                    portfolio_id=portfolio_id,
                    status=ThesisStatus.UNDER_REVIEW,
                    current_version=1,
                ),
                MeetingModel(
                    id=meeting_id,
                    constitution_id=constitution_id,
                    portfolio_id=portfolio_id,
                    meeting_type="opportunity",
                    trigger_type="manual",
                    status=MeetingStatus.IN_PROGRESS,
                ),
                *[
                    AgentModel(id=agent_id, name=role)
                    for role, agent_id in participant_ids.items()
                ],
            ]
        )
        session.commit()

    thesis_repository = ThesisRepository(session_factory)
    meeting_repository = MeetingRepository(session_factory)
    vote_repository = VoteRepository(session_factory)
    decision_repository = DecisionRepository(session_factory)
    event_publisher = EventPublisher(EventRepository(session_factory))
    thesis_service = ThesisService(thesis_repository, ThesisVersionRepository(session_factory))
    meeting_service = MeetingService(
        meeting_repository,
        MeetingParticipantRepository(session_factory),
        MeetingMessageRepository(session_factory),
    )
    decision_service = DecisionService(decision_repository, thesis_service, meeting_service)
    vote_service = VoteService(vote_repository)

    runtime = MeetingRuntimeStub(
        chairman=ChairmanRuntimeStub(),
        runtime=DeterministicRoleRuntime(),
        vote_service=vote_service,
        decision_service=decision_service,
        event_publisher=event_publisher,
    )

    meeting = meeting_repository.get(meeting_id)
    thesis = thesis_repository.get(thesis_id)
    assert meeting is not None
    assert thesis is not None
    return runtime, meeting, thesis, participant_ids, meeting_repository, thesis_repository
