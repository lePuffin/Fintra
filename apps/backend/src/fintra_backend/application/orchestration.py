from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from uuid import UUID

from fintra_backend.application.state import ApplicationServices
from fintra_backend.contracts.enums import DecisionType, VoteType
from fintra_backend.contracts.events import ApiEventName, WebSocketTopic
from fintra_backend.db.models import (
    DocumentModel,
    FactModel,
    IdeaModel,
    KnowledgeEntryModel,
    MeetingDecisionModel,
    MeetingMessageModel,
    MeetingModel,
    MeetingVoteModel,
    PositionModel,
    ReportModel,
    ReportVersionModel,
    SourceModel,
    ThesisModel,
    ThesisVersionModel,
    ToolInvocationModel,
)
from fintra_backend.domain.research import IngestionResult
from fintra_backend.domain.tool_gateway import ToolExecutionResult
from fintra_backend.domain.types import FactCategory, MemoryCategory, MemoryScope


@dataclass(slots=True)
class BroadcastEvent:
    topic: str
    event_name: str
    payload: dict[str, object]


@dataclass(slots=True)
class MeetingHistory:
    messages: list[MeetingMessageModel]
    votes: list[MeetingVoteModel]
    decisions: list[MeetingDecisionModel]


@dataclass(slots=True)
class MeetingCreationResult:
    meeting: MeetingModel
    events: list[BroadcastEvent] = field(default_factory=list)


@dataclass(slots=True)
class VoteResult:
    vote: MeetingVoteModel
    events: list[BroadcastEvent] = field(default_factory=list)


@dataclass(slots=True)
class DecisionResult:
    decision: MeetingDecisionModel
    thesis: ThesisModel
    report_version: ReportVersionModel
    events: list[BroadcastEvent] = field(default_factory=list)


class ResourceNotFoundError(LookupError):
    """Raised when an orchestrated resource cannot be found."""


@dataclass(slots=True)
class MeetingOrchestrator:
    services: ApplicationServices

    # Thesis operations -------------------------------------------------
    def create_thesis(self, portfolio_id: UUID) -> ThesisModel:
        return self.services.thesis_service.create_thesis(portfolio_id)

    def list_theses(self) -> list[ThesisModel]:
        return self.services.thesis_repository.list_all()

    def get_thesis(self, thesis_id: UUID) -> ThesisModel:
        thesis = self.services.thesis_repository.get(thesis_id)
        if thesis is None:
            raise ResourceNotFoundError("Thesis not found")
        return thesis

    def list_thesis_versions(self, thesis_id: UUID) -> list[ThesisVersionModel]:
        self.get_thesis(thesis_id)
        return self.services.thesis_version_repository.list_for_thesis(thesis_id)

    # Meeting operations ------------------------------------------------
    def create_and_start_meeting(
        self,
        *,
        constitution_id: UUID,
        portfolio_id: UUID,
        meeting_type: str,
        trigger_type: str,
        participant_ids: list[UUID],
    ) -> MeetingCreationResult:
        meeting = self.services.meeting_service.create_meeting(
            constitution_id=constitution_id,
            portfolio_id=portfolio_id,
            meeting_type=meeting_type,
            trigger_type=trigger_type,
            participant_ids=participant_ids,
        )
        started = self.services.meeting_service.start_meeting(meeting)
        return MeetingCreationResult(
            meeting=started,
            events=[
                BroadcastEvent(
                    topic=WebSocketTopic.MEETING_MESSAGE.value,
                    event_name=ApiEventName.MEETING_STARTED.value,
                    payload={"meeting_id": str(started.id)},
                )
            ],
        )

    def list_meetings(self) -> list[MeetingModel]:
        return self.services.meeting_repository.list_all()

    def get_meeting(self, meeting_id: UUID) -> MeetingModel:
        meeting = self.services.meeting_repository.get(meeting_id)
        if meeting is None:
            raise ResourceNotFoundError("Meeting not found")
        return meeting

    def meeting_history(self, meeting_id: UUID) -> MeetingHistory:
        messages = self.services.message_repository.list_for_meeting(meeting_id)
        votes = self.services.vote_repository.list_for_meeting(meeting_id)
        decisions = self.services.decision_repository.list_for_meeting(meeting_id)
        return MeetingHistory(messages=messages, votes=votes, decisions=decisions)

    def cast_vote(
        self,
        *,
        meeting_id: UUID,
        agent_id: UUID,
        vote: VoteType,
        confidence: int,
    ) -> VoteResult:
        recorded = self.services.vote_service.cast_vote(
            meeting_id=meeting_id,
            agent_id=agent_id,
            vote=vote,
            confidence=confidence,
        )
        return VoteResult(
            vote=recorded,
            events=[
                BroadcastEvent(
                    topic=WebSocketTopic.VOTE_UPDATE.value,
                    event_name=ApiEventName.VOTE_UPDATED.value,
                    payload={
                        "meeting_id": str(recorded.meeting_id),
                        "agent_id": str(recorded.agent_id),
                        "vote": recorded.vote.value,
                        "confidence": recorded.confidence,
                    },
                )
            ],
        )

    def create_decision(
        self,
        *,
        meeting_id: UUID,
        thesis_id: UUID,
        actor_role: str,
        decision_type: DecisionType,
        confidence: int,
        rationale: str,
        position_size: Decimal | None,
    ) -> DecisionResult:
        meeting = self.get_meeting(meeting_id)
        thesis = self.get_thesis(thesis_id)

        decision = self.services.decision_service.create_final_decision(
            meeting=meeting,
            thesis=thesis,
            actor_role=actor_role,
            decision_type=decision_type,
            confidence=confidence,
            rationale=rationale,
            position_size=position_size,
        )

        updated_thesis = self.get_thesis(thesis_id)
        closed_meeting = self.get_meeting(meeting_id)
        votes = self.services.vote_repository.list_for_meeting(meeting_id)
        report_version = self.services.report_service.generate_meeting_report(
            meeting=closed_meeting,
            votes=votes,
            decision=decision,
        )

        return DecisionResult(
            decision=decision,
            thesis=updated_thesis,
            report_version=report_version,
            events=[
                BroadcastEvent(
                    topic=WebSocketTopic.MEETING_COMPLETE.value,
                    event_name=ApiEventName.DECISION_CREATED.value,
                    payload={
                        "meeting_id": str(meeting_id),
                        "decision_type": decision.action.value,
                        "resulting_thesis_status": updated_thesis.status.value,
                    },
                )
            ],
        )

    # Reporting ---------------------------------------------------------
    def list_reports(self) -> list[ReportModel]:
        return self.services.report_repository.list_all()

    def get_report_for_meeting(self, meeting_id: UUID) -> ReportModel:
        report = self.services.report_repository.get_for_meeting(meeting_id)
        if report is None:
            raise ResourceNotFoundError("Report not found")
        return report

    def get_report(self, report_id: UUID) -> ReportModel:
        report = self.services.report_repository.get(report_id)
        if report is None:
            raise ResourceNotFoundError("Report not found")
        return report

    def list_report_versions(self, report_id: UUID) -> list[ReportVersionModel]:
        self.get_report(report_id)
        return self.services.report_repository.list_versions(report_id)

    def get_report_version(self, report_id: UUID, version_number: int) -> ReportVersionModel:
        version = self.services.report_repository.get_version(report_id, version_number)
        if version is None:
            raise ResourceNotFoundError("Report version not found")
        return version

    # Portfolio ---------------------------------------------------------
    def list_positions(self, portfolio_id: UUID) -> list[PositionModel]:
        return self.services.position_repository.list_for_portfolio(portfolio_id)

    def exposure_snapshot(self, portfolio_id: UUID) -> dict[str, int]:
        return self.services.portfolio_service.exposure_snapshot(portfolio_id)

    # Observability -----------------------------------------------------
    def meeting_cost(self, meeting_id: UUID) -> Decimal:
        return self.services.observability_service.meeting_cost(meeting_id)

    def cost_by_agent(self, meeting_id: UUID) -> dict[UUID, Decimal]:
        return self.services.observability_service.cost_by_agent(meeting_id)

    # Research ----------------------------------------------------------
    def ingest_research(
        self,
        *,
        source_type: str,
        title: str,
        content: str,
        url: str | None = None,
        publisher: str | None = None,
        trust_score: int | None = None,
    ) -> IngestionResult:
        return self.services.research_service.ingest_source(
            source_type=source_type,
            title=title,
            content=content,
            url=url,
            publisher=publisher,
            trust_score=trust_score,
        )

    def extract_fact(
        self,
        *,
        source_id: UUID,
        fact_text: str,
        category: FactCategory,
        extraction_confidence: int,
        document_id: UUID | None = None,
        security_id: UUID | None = None,
    ) -> FactModel:
        return self.services.research_service.extract_fact(
            source_id=source_id,
            fact_text=fact_text,
            category=category,
            extraction_confidence=extraction_confidence,
            document_id=document_id,
            security_id=security_id,
        )

    def create_lead(
        self,
        *,
        source_type: str,
        title: str,
        description: str,
        security_id: UUID | None = None,
        source_quality: int = 50,
        novelty: int = 50,
        impact: int = 50,
        relevance: int = 50,
        cross_confirmation: int = 50,
    ) -> IdeaModel:
        return self.services.research_service.create_discovery_candidate(
            source_type=source_type,
            title=title,
            description=description,
            security_id=security_id,
            source_quality=source_quality,
            novelty=novelty,
            impact=impact,
            relevance=relevance,
            cross_confirmation=cross_confirmation,
        )

    def screen_lead(self, *, idea_id: UUID, promotion_threshold: int = 60) -> IdeaModel:
        idea = self.services.idea_repository.get(idea_id)
        if idea is None:
            raise ResourceNotFoundError("Idea not found")
        return self.services.research_service.screen_candidate(
            idea_id=idea_id,
            promotion_threshold=promotion_threshold,
        )

    def promote_lead_to_thesis(self, *, idea_id: UUID, portfolio_id: UUID) -> ThesisModel:
        idea = self.services.idea_repository.get(idea_id)
        if idea is None:
            raise ResourceNotFoundError("Idea not found")
        thesis = self.services.thesis_service.create_thesis(portfolio_id)
        self.services.research_service.link_idea_to_thesis(
            idea_id=idea_id,
            thesis_id=thesis.id,
        )
        self.services.memory_service.link(
            from_type="idea",
            from_id=idea_id,
            to_type="thesis",
            to_id=thesis.id,
            relationship="promoted_to",
        )
        return thesis

    def list_leads(self) -> list[IdeaModel]:
        return self.services.idea_repository.list_all()

    def list_sources(self) -> list[SourceModel]:
        return self.services.source_repository.list_all()

    def list_documents_for_source(self, source_id: UUID) -> list[DocumentModel]:
        return self.services.document_repository.list_for_source(source_id)

    def list_facts_for_security(self, security_id: UUID) -> list[FactModel]:
        return self.services.fact_repository.list_for_security(security_id)

    # Memory ------------------------------------------------------------
    def record_firm_knowledge(
        self,
        *,
        category: MemoryCategory,
        title: str,
        content: str,
        creator: str,
        importance: int = 50,
        confidence: int = 50,
        source: str | None = None,
        reason: str | None = None,
    ) -> KnowledgeEntryModel:
        return self.services.memory_service.record_memory(
            scope=MemoryScope.FIRM,
            category=category,
            title=title,
            content=content,
            creator=creator,
            importance=importance,
            confidence=confidence,
            source=source,
            reason=reason,
        )

    def firm_knowledge(
        self,
        *,
        category: MemoryCategory | None = None,
    ) -> list[KnowledgeEntryModel]:
        return self.services.memory_service.firm_knowledge(category=category)

    def working_memory(self, meeting_id: UUID) -> list[KnowledgeEntryModel]:
        return self.services.memory_service.working_memory(meeting_id)

    # Tool gateway ------------------------------------------------------
    def invoke_tool(
        self,
        *,
        role: str,
        tool_name: str,
        request: dict[str, object],
        meeting_id: UUID | None = None,
        agent_id: UUID | None = None,
    ) -> ToolExecutionResult:
        return self.services.tool_gateway_service.execute(
            role=role,
            tool_name=tool_name,
            request=request,
            meeting_id=meeting_id,
            agent_id=agent_id,
        )

    def tool_audit(self, meeting_id: UUID) -> list[ToolInvocationModel]:
        return self.services.tool_gateway_service.audit_trail(meeting_id)
