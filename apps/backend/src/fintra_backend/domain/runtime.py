from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from uuid import UUID

from fintra_backend.contracts.enums import DecisionType, VoteType
from fintra_backend.contracts.events import DomainEventName
from fintra_backend.db.models import MeetingModel, ThesisModel
from fintra_backend.domain.eventing import EventPublisher
from fintra_backend.domain.memory import MemoryService
from fintra_backend.domain.observability import ObservabilityService
from fintra_backend.domain.reporting import ReportService
from fintra_backend.domain.services import (
    DecisionService,
    DomainRuleViolation,
    MeetingService,
    VoteService,
)
from fintra_backend.domain.tool_gateway import (
    ToolExecutionError,
    ToolGatewayService,
    ToolPermissionError,
)
from fintra_backend.domain.types import AgentRole, MemoryCategory, MemoryScope


@dataclass(slots=True)
class RuntimeContext:
    """Retrieved context supplied to role strategies during a meeting."""

    memory_summaries: list[str] = field(default_factory=list)
    tool_findings: list[str] = field(default_factory=list)

    def evidence_suffix(self) -> str:
        parts: list[str] = []
        if self.memory_summaries:
            parts.append("Recall: " + "; ".join(self.memory_summaries))
        if self.tool_findings:
            parts.append("Tools: " + "; ".join(self.tool_findings))
        if not parts:
            return ""
        return " " + " ".join(parts)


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
    def run_research_lead(
        self,
        thesis: ThesisModel,
        context: RuntimeContext | None = None,
    ) -> StubAgentMessage:
        suffix = context.evidence_suffix() if context is not None else ""
        return StubAgentMessage(
            role="Research Lead",
            content=(
                "The thesis is positioned for upside based on current evidence. "
                f"Status: {thesis.status.value}.{suffix}"
            ),
            vote=VoteType.BUY,
            confidence=78,
        )

    def run_evaluation_lead(
        self,
        thesis: ThesisModel,
        context: RuntimeContext | None = None,
    ) -> StubAgentMessage:
        suffix = context.evidence_suffix() if context is not None else ""
        return StubAgentMessage(
            role="Evaluation Lead",
            content=(
                "Evidence quality is acceptable but requires discipline. "
                f"Status: {thesis.status.value}.{suffix}"
            ),
            vote=VoteType.HOLD,
            confidence=64,
        )

    def run_risk_officer(
        self,
        thesis: ThesisModel,
        context: RuntimeContext | None = None,
    ) -> StubAgentMessage:
        suffix = context.evidence_suffix() if context is not None else ""
        return StubAgentMessage(
            role="Risk Officer",
            content=(
                "Downside risk is contained but non-trivial. "
                f"Status: {thesis.status.value}.{suffix}"
            ),
            vote=VoteType.SELL,
            confidence=61,
        )

    def run_portfolio_manager(
        self,
        thesis: ThesisModel,
        context: RuntimeContext | None = None,
    ) -> StubAgentMessage:
        suffix = context.evidence_suffix() if context is not None else ""
        return StubAgentMessage(
            role="Portfolio Manager",
            content=(
                "The advisory set is mixed, but the thesis can proceed under "
                f"controlled exposure. Status: {thesis.status.value}.{suffix}"
            ),
        )


@dataclass(slots=True)
class MeetingRuntimeStub:
    chairman: ChairmanRuntimeStub
    runtime: DeterministicRoleRuntime
    vote_service: VoteService
    decision_service: DecisionService
    event_publisher: EventPublisher
    meeting_service: MeetingService | None = None
    report_service: ReportService | None = None
    observability_service: ObservabilityService | None = None
    memory_service: MemoryService | None = None
    tool_gateway_service: ToolGatewayService | None = None

    def run_meeting(
        self,
        *,
        meeting: MeetingModel,
        thesis: ThesisModel,
        participant_ids: dict[str, UUID],
    ) -> MeetingRunResult:
        context = self._build_context(meeting, thesis, participant_ids)

        messages = [self.chairman.meeting_started()]
        messages.append(self.runtime.run_research_lead(thesis, context))
        messages.append(self.runtime.run_evaluation_lead(thesis, context))
        messages.append(self.runtime.run_risk_officer(thesis, context))
        messages.append(self.chairman.request_vote())

        for message in messages:
            self._persist_message(meeting, message, participant_ids)
            if message.vote is not None and message.confidence is not None:
                agent_id = participant_ids[message.role]
                self.vote_service.cast_vote(
                    meeting_id=meeting.id,
                    agent_id=agent_id,
                    vote=message.vote,
                    confidence=message.confidence,
                )
                self._record_cost(meeting, agent_id)

        portfolio_manager_message = self.runtime.run_portfolio_manager(thesis, context)
        messages.append(portfolio_manager_message)
        self._persist_message(meeting, portfolio_manager_message, participant_ids)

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

        self._persist_runtime_artifacts(meeting, thesis, decision)
        self._generate_report(meeting, decision)

        return MeetingRunResult(
            messages=messages,
            decision_type=decision.action,
            rationale=decision.rationale,
        )

    def enforce_chairman_non_execution(self, actor_role: str) -> None:
        if actor_role == "Chairman Agent":
            raise DomainRuleViolation("Chairman Agent may not close meetings or execute portfolio changes")

    def _build_context(
        self,
        meeting: MeetingModel,
        thesis: ThesisModel,
        participant_ids: dict[str, UUID],
    ) -> RuntimeContext:
        context = RuntimeContext()
        if self.memory_service is not None:
            for entry in self.memory_service.retrieve_context(meeting_id=meeting.id, top_k=3):
                context.memory_summaries.append(entry.title)
        if self.tool_gateway_service is not None:
            context.tool_findings.extend(
                self._run_research_tools(meeting, thesis, participant_ids)
            )
        return context

    def _run_research_tools(
        self,
        meeting: MeetingModel,
        thesis: ThesisModel,
        participant_ids: dict[str, UUID],
    ) -> list[str]:
        if self.tool_gateway_service is None:
            return []
        agent_id = participant_ids.get(AgentRole.RESEARCH_LEAD.value)
        findings: list[str] = []
        try:
            result = self.tool_gateway_service.execute(
                role=AgentRole.RESEARCH_LEAD.value,
                tool_name="news_search",
                request={"query": f"thesis {thesis.id}"},
                meeting_id=meeting.id,
                agent_id=agent_id,
            )
        except (ToolPermissionError, ToolExecutionError):
            return findings
        results = result.response.get("results")
        if isinstance(results, list) and results:
            first = results[0]
            if isinstance(first, dict) and "title" in first:
                findings.append(str(first["title"]))
        return findings

    def _persist_runtime_artifacts(
        self,
        meeting: MeetingModel,
        thesis: ThesisModel,
        decision: object,
    ) -> None:
        if self.memory_service is None:
            return
        from fintra_backend.db.models import MeetingDecisionModel

        if not isinstance(decision, MeetingDecisionModel):
            return
        self.memory_service.record_memory(
            scope=MemoryScope.WORKING,
            category=MemoryCategory.OBSERVATION,
            title=f"Decision {decision.action.value} for thesis {thesis.id}",
            content=decision.rationale,
            creator=AgentRole.PORTFOLIO_MANAGER.value,
            importance=70,
            confidence=decision.confidence,
            meeting_id=meeting.id,
        )
        self.memory_service.record_thesis_memory(
            thesis_id=thesis.id,
            memory_type="decision",
            content=f"{decision.action.value}: {decision.rationale}",
            creator=AgentRole.PORTFOLIO_MANAGER.value,
        )
        self.memory_service.link(
            from_type="thesis",
            from_id=thesis.id,
            to_type="meeting",
            to_id=meeting.id,
            relationship="decided_in",
        )

    def _persist_message(
        self,
        meeting: MeetingModel,
        message: StubAgentMessage,
        participant_ids: dict[str, UUID],
    ) -> None:
        if self.meeting_service is None:
            return
        agent_id = participant_ids.get(message.role)
        if agent_id is None:
            return
        self.meeting_service.append_message(
            meeting_id=meeting.id,
            agent_id=agent_id,
            content=message.content,
        )

    def _record_cost(self, meeting: MeetingModel, agent_id: UUID) -> None:
        if self.observability_service is None:
            return
        self.observability_service.record_agent_cost(
            meeting_id=meeting.id,
            agent_id=agent_id,
            model_name="deterministic-stub",
            model_version="1",
            input_tokens=100,
            output_tokens=40,
            cost=Decimal("0.01"),
            duration_ms=500,
        )

    def _generate_report(self, meeting: MeetingModel, decision: object) -> None:
        if self.report_service is None:
            return
        from fintra_backend.db.models import MeetingDecisionModel

        if not isinstance(decision, MeetingDecisionModel):
            return
        self.report_service.generate_meeting_report(
            meeting=meeting,
            votes=self.vote_service.vote_repository.list_for_meeting(meeting.id),
            decision=decision,
        )