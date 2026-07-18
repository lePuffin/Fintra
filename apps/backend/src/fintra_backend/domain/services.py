from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID, uuid4

from fintra_backend.contracts.enums import DecisionType, ThesisStatus, VoteType
from fintra_backend.db.models import (
    MeetingDecisionModel,
    MeetingMessageModel,
    MeetingModel,
    MeetingParticipantModel,
    MeetingVoteModel,
    ThesisModel,
    ThesisVersionModel,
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
from fintra_backend.domain.types import MeetingStatus


class DomainRuleViolation(ValueError):
    """Raised when a domain rule is violated."""


ALLOWED_THESIS_TRANSITIONS: dict[ThesisStatus, set[ThesisStatus]] = {
    ThesisStatus.DISCOVERED: {
        ThesisStatus.RESEARCHING,
        ThesisStatus.HOLD,
        ThesisStatus.REJECTED,
        ThesisStatus.ARCHIVED,
    },
    ThesisStatus.RESEARCHING: {
        ThesisStatus.UNDER_REVIEW,
        ThesisStatus.HOLD,
        ThesisStatus.REJECTED,
        ThesisStatus.ARCHIVED,
    },
    ThesisStatus.UNDER_REVIEW: {
        ThesisStatus.APPROVED,
        ThesisStatus.HOLD,
        ThesisStatus.REJECTED,
        ThesisStatus.ACTIVE,
        ThesisStatus.CLOSED,
    },
    ThesisStatus.APPROVED: {ThesisStatus.ACTIVE, ThesisStatus.HOLD, ThesisStatus.CLOSED},
    ThesisStatus.REJECTED: {ThesisStatus.ARCHIVED},
    ThesisStatus.HOLD: {
        ThesisStatus.RESEARCHING,
        ThesisStatus.UNDER_REVIEW,
        ThesisStatus.APPROVED,
        ThesisStatus.ACTIVE,
        ThesisStatus.CLOSED,
        ThesisStatus.REJECTED,
        ThesisStatus.ARCHIVED,
    },
    ThesisStatus.ACTIVE: {ThesisStatus.HOLD, ThesisStatus.CLOSED},
    ThesisStatus.CLOSED: {ThesisStatus.ARCHIVED},
    ThesisStatus.ARCHIVED: set(),
}


@dataclass(slots=True)
class ThesisService:
    thesis_repository: ThesisRepository
    thesis_version_repository: ThesisVersionRepository

    def create_thesis(self, portfolio_id: UUID) -> ThesisModel:
        thesis = ThesisModel(
            id=uuid4(),
            portfolio_id=portfolio_id,
            status=ThesisStatus.DISCOVERED,
            current_version=1,
        )
        created = self.thesis_repository.create(thesis)
        self.thesis_version_repository.create(
            ThesisVersionModel(
                id=uuid4(),
                thesis_id=created.id,
                version_number=1,
                direction="undecided",
                confidence=0,
                thesis_markdown="# Thesis\n\nInitial thesis created.",
            )
        )
        return created

    def transition_status(self, thesis: ThesisModel, new_status: ThesisStatus) -> ThesisModel:
        allowed = ALLOWED_THESIS_TRANSITIONS[thesis.status]
        if new_status not in allowed:
            raise DomainRuleViolation(
                f"Invalid thesis transition from {thesis.status.value} to {new_status.value}"
            )

        thesis.status = new_status
        updated = (
            self.thesis_repository.create(thesis)
            if self.thesis_repository.get(thesis.id) is None
            else self.thesis_repository.update(thesis)
        )
        current_versions = self.thesis_version_repository.list_for_thesis(updated.id)
        next_version = len(current_versions) + 1
        self.thesis_version_repository.create(
            ThesisVersionModel(
                id=uuid4(),
                thesis_id=updated.id,
                version_number=next_version,
                direction="long" if new_status in {ThesisStatus.APPROVED, ThesisStatus.ACTIVE} else "neutral",
                confidence=0,
                thesis_markdown=f"# Thesis Version {next_version}\n\nStatus changed to {new_status.value}.",
            )
        )
        return updated


@dataclass(slots=True)
class MeetingService:
    meeting_repository: MeetingRepository
    participant_repository: MeetingParticipantRepository
    message_repository: MeetingMessageRepository

    def create_meeting(
        self,
        *,
        constitution_id: UUID,
        portfolio_id: UUID,
        meeting_type: str,
        trigger_type: str,
        participant_ids: list[UUID],
    ) -> MeetingModel:
        meeting = self.meeting_repository.create(
            MeetingModel(
                id=uuid4(),
                constitution_id=constitution_id,
                portfolio_id=portfolio_id,
                meeting_type=meeting_type,
                trigger_type=trigger_type,
                status=MeetingStatus.CREATED,
            )
        )
        self.participant_repository.create_many(
            [
                MeetingParticipantModel(
                    id=uuid4(),
                    meeting_id=meeting.id,
                    agent_id=participant_id,
                )
                for participant_id in participant_ids
            ]
        )
        return meeting

    def start_meeting(self, meeting: MeetingModel) -> MeetingModel:
        if meeting.status is not MeetingStatus.CREATED:
            raise DomainRuleViolation("Only created meetings can be started")
        meeting.status = MeetingStatus.IN_PROGRESS
        return self.meeting_repository.update(meeting)

    def close_meeting(self, meeting: MeetingModel, actor_role: str) -> MeetingModel:
        if actor_role != "Portfolio Manager":
            raise DomainRuleViolation("Only the Portfolio Manager may close a meeting")
        if meeting.status is not MeetingStatus.IN_PROGRESS:
            raise DomainRuleViolation("Only in-progress meetings can be closed")
        meeting.status = MeetingStatus.COMPLETED
        return self.meeting_repository.update(meeting)

    def append_message(
        self,
        *,
        meeting_id: UUID,
        agent_id: UUID,
        content: str,
        message_type: str = "discussion",
    ) -> MeetingMessageModel:
        return self.message_repository.create(
            MeetingMessageModel(
                id=uuid4(),
                meeting_id=meeting_id,
                agent_id=agent_id,
                content=content,
                message_type=message_type,
            )
        )


@dataclass(slots=True)
class VoteService:
    vote_repository: VoteRepository

    def cast_vote(
        self,
        meeting_id: UUID,
        agent_id: UUID,
        vote: VoteType,
        confidence: int,
    ) -> MeetingVoteModel:
        if not 0 <= confidence <= 100:
            raise DomainRuleViolation("Vote confidence must be between 0 and 100")
        return self.vote_repository.create(
            MeetingVoteModel(
                id=uuid4(),
                meeting_id=meeting_id,
                agent_id=agent_id,
                vote=vote,
                confidence=confidence,
            )
        )


@dataclass(slots=True)
class DecisionService:
    decision_repository: DecisionRepository
    thesis_service: ThesisService
    meeting_service: MeetingService

    def create_final_decision(
        self,
        meeting: MeetingModel,
        thesis: ThesisModel,
        actor_role: str,
        decision_type: DecisionType,
        confidence: int,
        rationale: str,
        position_size: Decimal | None = None,
    ) -> MeetingDecisionModel:
        if actor_role != "Portfolio Manager":
            raise DomainRuleViolation("Only the Portfolio Manager may create final decisions")
        if meeting.status is not MeetingStatus.IN_PROGRESS:
            raise DomainRuleViolation("Final decisions require an in-progress meeting")
        if not 0 <= confidence <= 100:
            raise DomainRuleViolation("Decision confidence must be between 0 and 100")

        resulting_status = self._resulting_status(thesis.status, decision_type)
        self.thesis_service.transition_status(thesis, resulting_status)
        self.meeting_service.close_meeting(meeting, actor_role)

        return self.decision_repository.create(
            MeetingDecisionModel(
                id=uuid4(),
                meeting_id=meeting.id,
                action=decision_type,
                confidence=confidence,
                position_size=position_size,
                rationale=rationale,
            )
        )

    @staticmethod
    def _resulting_status(current_status: ThesisStatus, decision_type: DecisionType) -> ThesisStatus:
        if decision_type in {DecisionType.BUY, DecisionType.SHORT}:
            return ThesisStatus.ACTIVE
        if decision_type in {DecisionType.SELL, DecisionType.COVER}:
            return ThesisStatus.CLOSED
        if decision_type is DecisionType.HOLD:
            return ThesisStatus.ACTIVE if current_status is ThesisStatus.ACTIVE else ThesisStatus.HOLD
        if decision_type is DecisionType.DROP:
            return ThesisStatus.REJECTED
        raise DomainRuleViolation(f"Unsupported decision type: {decision_type.value}")
