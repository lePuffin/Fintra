from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from fintra_backend.contracts.enums import DecisionType, VoteType
from fintra_backend.contracts.events import DomainEventName
from fintra_backend.db.models import MeetingModel, ThesisModel
from fintra_backend.domain.eventing import EventPublisher
from fintra_backend.domain.services import DecisionService, DomainRuleViolation, VoteService


@dataclass(slots=True)
class StubAgentMessage:
    role: str
    content: str
    vote: VoteType | None = None
    confidence: int | None = None


@dataclass(slots=True)
class MeetingRunResult:
    messages: list[StubAgentMessage]
    decision_type: DecisionType
    rationale: str


class ChairmanRuntimeStub:
    def meeting_started(self) -> StubAgentMessage:
        return StubAgentMessage(
            role="Chairman Agent",
            content="Meeting started. Present your cases clearly and stay within the decision scope.",
        )

    def request_vote(self) -> StubAgentMessage:
        return StubAgentMessage(
            role="Chairman Agent",
            content="Vote requested. Each agent should provide advisory conviction and confidence.",
        )

    def request_research(self) -> StubAgentMessage:
        return StubAgentMessage(
            role="Chairman Agent",
            content="Additional research requested before final decision.",
        )

    def request_risk_review(self) -> StubAgentMessage:
        return StubAgentMessage(
            role="Chairman Agent",
            content="Risk review requested before Portfolio Manager closes the meeting.",
        )


class DeterministicRoleRuntime:
    def run_research_lead(self, thesis: ThesisModel) -> StubAgentMessage:
        return StubAgentMessage(
            role="Research Lead",
            content=f"The thesis is positioned for upside based on current evidence. Status: {thesis.status.value}.",
            vote=VoteType.BUY,
            confidence=78,
        )

    def run_evaluation_lead(self, thesis: ThesisModel) -> StubAgentMessage:
        return StubAgentMessage(
            role="Evaluation Lead",
            content=f"Evidence quality is acceptable but requires discipline. Status: {thesis.status.value}.",
            vote=VoteType.HOLD,
            confidence=64,
        )

    def run_risk_officer(self, thesis: ThesisModel) -> StubAgentMessage:
        return StubAgentMessage(
            role="Risk Officer",
            content=f"Downside risk is contained but non-trivial. Status: {thesis.status.value}.",
            vote=VoteType.SELL,
            confidence=61,
        )

    def run_portfolio_manager(self, thesis: ThesisModel) -> StubAgentMessage:
        return StubAgentMessage(
            role="Portfolio Manager",
            content=f"The advisory set is mixed, but the thesis can proceed under controlled exposure. Status: {thesis.status.value}.",
        )


@dataclass(slots=True)
class MeetingRuntimeStub:
    chairman: ChairmanRuntimeStub
    runtime: DeterministicRoleRuntime
    vote_service: VoteService
    decision_service: DecisionService
    event_publisher: EventPublisher

    def run_meeting(
        self,
        *,
        meeting: MeetingModel,
        thesis: ThesisModel,
        participant_ids: dict[str, UUID],
    ) -> MeetingRunResult:
        messages = [self.chairman.meeting_started()]
        messages.append(self.runtime.run_research_lead(thesis))
        messages.append(self.runtime.run_evaluation_lead(thesis))
        messages.append(self.runtime.run_risk_officer(thesis))
        messages.append(self.chairman.request_vote())

        for message in messages:
            if message.vote is not None and message.confidence is not None:
                agent_id = participant_ids[message.role]
                self.vote_service.cast_vote(
                    meeting_id=meeting.id,
                    agent_id=agent_id,
                    vote=message.vote,
                    confidence=message.confidence,
                )

        messages.append(self.runtime.run_portfolio_manager(thesis))

        decision = self.decision_service.create_final_decision(
            meeting=meeting,
            thesis=thesis,
            actor_role="Portfolio Manager",
            decision_type=DecisionType.BUY,
            confidence=79,
            rationale="Deterministic runtime selected a controlled BUY based on advisory votes.",
        )

        self.event_publisher.publish(
            domain_event_name=DomainEventName.CHAIRMAN_REQUESTED_VOTE,
            aggregate_type="meeting",
            aggregate_id=meeting.id,
            payload={"meeting_id": str(meeting.id)},
        )

        return MeetingRunResult(
            messages=messages,
            decision_type=decision.action,
            rationale=decision.rationale,
        )

    def enforce_chairman_non_execution(self, actor_role: str) -> None:
        if actor_role == "Chairman Agent":
            raise DomainRuleViolation("Chairman Agent may not close meetings or execute portfolio changes")