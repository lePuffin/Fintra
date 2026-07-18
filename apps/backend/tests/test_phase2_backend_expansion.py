from __future__ import annotations

import uuid

from fintra_backend.contracts.enums import ThesisStatus
from fintra_backend.db.base import Base
from fintra_backend.db.models import AgentModel, ConstitutionModel, PortfolioModel
from fintra_backend.db.repositories import (
    MeetingMessageRepository,
    MeetingParticipantRepository,
    ThesisVersionRepository,
)
from fintra_backend.db.session import create_engine, create_session_factory
from fintra_backend.domain.services import MeetingService, ThesisService


def test_phase2_persists_participants_messages_and_thesis_versions() -> None:
    session_factory = create_session_factory("sqlite:///:memory:")
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory.configure(bind=engine)

    portfolio_id = uuid.uuid4()
    constitution_id = uuid.uuid4()
    agent_ids = [uuid.uuid4(), uuid.uuid4()]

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
                AgentModel(id=agent_ids[0], name="Research Lead"),
                AgentModel(id=agent_ids[1], name="Portfolio Manager"),
            ]
        )
        session.commit()

    thesis_service = ThesisService(
        thesis_repository=__import__("fintra_backend.db.repositories", fromlist=["ThesisRepository"]).ThesisRepository(session_factory),
        thesis_version_repository=ThesisVersionRepository(session_factory),
    )
    thesis = thesis_service.create_thesis(portfolio_id)
    thesis = thesis_service.transition_status(thesis, ThesisStatus.RESEARCHING)

    meeting_service = MeetingService(
        meeting_repository=__import__("fintra_backend.db.repositories", fromlist=["MeetingRepository"]).MeetingRepository(session_factory),
        participant_repository=MeetingParticipantRepository(session_factory),
        message_repository=MeetingMessageRepository(session_factory),
    )
    meeting = meeting_service.create_meeting(
        constitution_id=constitution_id,
        portfolio_id=portfolio_id,
        meeting_type="opportunity",
        trigger_type="manual",
        participant_ids=agent_ids,
    )
    message = meeting_service.append_message(
        meeting_id=meeting.id,
        agent_id=agent_ids[0],
        content="Initial research summary.",
    )

    participants = MeetingParticipantRepository(session_factory).list_for_meeting(meeting.id)
    messages = MeetingMessageRepository(session_factory).list_for_meeting(meeting.id)
    thesis_versions = ThesisVersionRepository(session_factory).list_for_thesis(thesis.id)

    assert len(participants) == 2
    assert len(messages) == 1
    assert message.content == "Initial research summary."
    assert len(thesis_versions) == 2
    assert thesis_versions[-1].version_number == 2