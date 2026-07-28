from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID, uuid4

from fastapi import APIRouter, Header, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select

from fintra_backend.application.orchestration import (
    BroadcastEvent,
    MeetingOrchestrator,
    ResourceNotFoundError,
)
from fintra_backend.application.state import ApplicationServices, build_application_services
from fintra_backend.contracts.dtos import (
    DecisionDTO,
    DocumentDTO,
    ExposureSnapshotDTO,
    FactDTO,
    IngestionResultDTO,
    KnowledgeEntryDTO,
    LeadDTO,
    MeetingDTO,
    PositionDTO,
    ReportDTO,
    ReportVersionDTO,
    SourceDTO,
    ThesisDTO,
    ToolExecutionResultDTO,
    ToolInvocationDTO,
    VoteDTO,
)
from fintra_backend.contracts.enums import DecisionType, VoteType
from fintra_backend.db.models import (
    AgentModel,
    ConstitutionModel,
    DocumentModel,
    FactModel,
    IdeaModel,
    KnowledgeEntryModel,
    MeetingModel,
    MeetingParticipantModel,
    PortfolioModel,
    SourceModel,
    ToolInvocationModel,
)
from fintra_backend.domain.research import ResearchIngestionError
from fintra_backend.domain.tool_gateway import ToolExecutionError, ToolPermissionError
from fintra_backend.domain.types import FactCategory, MeetingStatus, MemoryCategory
from fintra_backend.domain.broker import KillSwitch, TradingEnablementGate
from fintra_backend.foundation.audit import AuditLogger
from fintra_backend.foundation.security import SecurityContext, build_security_context
from fintra_backend.foundation.settings import Settings, load_settings


class ApiModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CreateThesisRequest(ApiModel):
    portfolio_id: UUID


class CreateMeetingRequest(ApiModel):
    constitution_id: UUID
    portfolio_id: UUID
    meeting_type: str
    trigger_type: str
    participant_ids: list[UUID] = Field(default_factory=list)


class RequestDecisionPayload(ApiModel):
    thesis_id: UUID
    actor_role: str
    decision_type: DecisionType
    confidence: int = Field(ge=0, le=100)
    rationale: str
    position_size: Decimal | None = None


class CastVoteRequest(ApiModel):
    agent_id: UUID
    vote: VoteType
    confidence: int = Field(ge=0, le=100)


class IngestResearchRequest(ApiModel):
    source_type: str
    title: str
    content: str
    url: str | None = None
    publisher: str | None = None
    trust_score: int | None = None


class ExtractFactRequest(ApiModel):
    source_id: UUID
    fact_text: str
    category: FactCategory
    extraction_confidence: int = Field(ge=0, le=100)
    document_id: UUID | None = None
    security_id: UUID | None = None


class CreateLeadRequest(ApiModel):
    source_type: str
    title: str
    description: str
    security_id: UUID | None = None
    source_quality: int = Field(default=50, ge=0, le=100)
    novelty: int = Field(default=50, ge=0, le=100)
    impact: int = Field(default=50, ge=0, le=100)
    relevance: int = Field(default=50, ge=0, le=100)
    cross_confirmation: int = Field(default=50, ge=0, le=100)


class ScreenLeadRequest(ApiModel):
    promotion_threshold: int = Field(default=60, ge=0, le=100)


class PromoteLeadRequest(ApiModel):
    portfolio_id: UUID


class RecordKnowledgeRequest(ApiModel):
    category: MemoryCategory
    title: str
    content: str
    creator: str
    importance: int = Field(default=50, ge=0, le=100)
    confidence: int = Field(default=50, ge=0, le=100)
    source: str | None = None
    reason: str | None = None


class InvokeToolRequest(ApiModel):
    role: str
    tool_name: str
    request: dict[str, object] = Field(default_factory=dict)
    meeting_id: UUID | None = None
    agent_id: UUID | None = None


class WebSocketEvent(ApiModel):
    topic: str
    event_name: str
    payload: dict[str, object]


class DemoRunResponse(ApiModel):
    meeting_id: UUID
    message_count: int
    vote_count: int


class EngageKillSwitchRequest(ApiModel):
    reason: str = Field(min_length=1)


class KillSwitchStatusResponse(ApiModel):
    engaged: bool
    reason: str | None = None


class TradingStatusResponse(ApiModel):
    live_trading_enabled: bool
    kill_switch_engaged: bool


class AuditRecordResponse(ApiModel):
    timestamp: str
    actor: str
    action: str
    outcome: str
    detail: str | None = None


class MeetingHistoryEntry(ApiModel):
    entry_type: str
    agent_id: UUID | None = None
    content: str | None = None
    message_type: str | None = None
    vote: VoteType | None = None
    confidence: int | None = None
    decision_type: DecisionType | None = None
    rationale: str | None = None


class ThesisVersionDTO(ApiModel):
    thesis_id: UUID
    version_number: int
    direction: str
    confidence: int
    thesis_markdown: str


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: set[WebSocket] = set()
        self.messages: list[WebSocketEvent] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        self._connections.discard(websocket)

    async def broadcast(self, event: WebSocketEvent) -> None:
        self.messages.append(event)
        stale: list[WebSocket] = []
        for connection in self._connections:
            try:
                await connection.send_json(event.model_dump(mode="json"))
            except RuntimeError:
                stale.append(connection)
        for connection in stale:
            self.disconnect(connection)


@dataclass(slots=True)
class ApplicationState:
    services: ApplicationServices
    orchestrator: MeetingOrchestrator
    websocket_manager: ConnectionManager
    settings: Settings
    security: SecurityContext
    trading_gate: TradingEnablementGate

    @property
    def thesis_repository(self) -> object:
        return self.services.thesis_repository

    @property
    def meeting_repository(self) -> object:
        return self.services.meeting_repository

    @property
    def vote_repository(self) -> object:
        return self.services.vote_repository

    @property
    def decision_repository(self) -> object:
        return self.services.decision_repository

    @property
    def thesis_service(self) -> object:
        return self.services.thesis_service

    @property
    def meeting_service(self) -> object:
        return self.services.meeting_service

    @property
    def vote_service(self) -> object:
        return self.services.vote_service

    @property
    def decision_service(self) -> object:
        return self.services.decision_service


def create_application_state(
    database_url: str = "sqlite:///./data/fintra.db",
    settings: Settings | None = None,
) -> ApplicationState:
    resolved_settings = settings if settings is not None else load_settings()
    services = build_application_services(database_url, settings=resolved_settings)
    security = build_security_context(
        enabled=resolved_settings.auth_enabled,
        token_specs=resolved_settings.auth_tokens,
        mfa_required_actions=resolved_settings.mfa_required_actions,
        audit=AuditLogger(),
    )
    trading_gate = TradingEnablementGate(
        live_trading_enabled=resolved_settings.live_trading_enabled,
        kill_switch=KillSwitch(),
    )
    return ApplicationState(
        services=services,
        orchestrator=MeetingOrchestrator(services),
        websocket_manager=ConnectionManager(),
        settings=resolved_settings,
        security=security,
        trading_gate=trading_gate,
    )


def _to_ws_event(event: BroadcastEvent) -> WebSocketEvent:
    return WebSocketEvent(
        topic=event.topic,
        event_name=event.event_name,
        payload=event.payload,
    )


def _source_dto(source: SourceModel) -> SourceDTO:
    return SourceDTO(
        id=source.id,
        source_type=source.source_type,
        title=source.title,
        url=source.url,
        publisher=source.publisher,
        trust_score=source.trust_score,
    )


def _document_dto(document: DocumentModel) -> DocumentDTO:
    return DocumentDTO(
        id=document.id,
        source_id=document.source_id,
        lifecycle_state=document.lifecycle_state.value,
        content=document.content,
    )


def _fact_dto(fact: FactModel) -> FactDTO:
    return FactDTO(
        id=fact.id,
        source_id=fact.source_id,
        document_id=fact.document_id,
        security_id=fact.security_id,
        fact_text=fact.fact_text,
        category=fact.category.value,
        confidence=fact.confidence,
        trust_score=fact.trust_score,
        version=fact.version,
    )


def _lead_dto(lead: IdeaModel) -> LeadDTO:
    return LeadDTO(
        id=lead.id,
        source_type=lead.source_type,
        title=lead.title,
        description=lead.description,
        status=lead.status.value,
        discovery_score=lead.discovery_score,
        security_id=lead.security_id,
        thesis_id=lead.thesis_id,
    )


def _knowledge_dto(entry: KnowledgeEntryModel) -> KnowledgeEntryDTO:
    return KnowledgeEntryDTO(
        id=entry.id,
        scope=entry.scope.value,
        category=entry.category.value,
        title=entry.title,
        content=entry.content,
        importance=entry.importance,
        confidence=entry.confidence,
        creator=entry.creator,
        meeting_id=entry.meeting_id,
    )


def _invocation_dto(invocation: ToolInvocationModel) -> ToolInvocationDTO:
    return ToolInvocationDTO(
        id=invocation.id,
        tool_name=invocation.tool_name,
        role=invocation.role,
        risk_level=invocation.risk_level,
        status=invocation.status,
        latency_ms=invocation.latency_ms,
        meeting_id=invocation.meeting_id,
        agent_id=invocation.agent_id,
    )


def create_router(state: ApplicationState) -> APIRouter:
    router = APIRouter(prefix="/api/v1")
    orchestrator = state.orchestrator

    demo_portfolio_id = UUID("11111111-1111-1111-1111-111111111111")
    demo_constitution_id = UUID("22222222-2222-2222-2222-222222222222")
    demo_roles = [
        "Research Lead",
        "Evaluation Lead",
        "Risk Officer",
        "Portfolio Manager",
    ]

    @router.post("/theses", response_model=ThesisDTO)
    def create_thesis(request: CreateThesisRequest) -> ThesisDTO:
        thesis = orchestrator.create_thesis(request.portfolio_id)
        return ThesisDTO(
            id=thesis.id,
            portfolio_id=thesis.portfolio_id,
            status=thesis.status,
            current_version=thesis.current_version,
        )

    @router.get("/theses", response_model=list[ThesisDTO])
    def list_theses() -> list[ThesisDTO]:
        return [
            ThesisDTO(
                id=thesis.id,
                portfolio_id=thesis.portfolio_id,
                status=thesis.status,
                current_version=thesis.current_version,
            )
            for thesis in orchestrator.list_theses()
        ]

    @router.get("/theses/{thesis_id}", response_model=ThesisDTO)
    def get_thesis(thesis_id: UUID) -> ThesisDTO:
        try:
            thesis = orchestrator.get_thesis(thesis_id)
        except ResourceNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        return ThesisDTO(
            id=thesis.id,
            portfolio_id=thesis.portfolio_id,
            status=thesis.status,
            current_version=thesis.current_version,
        )

    @router.get("/theses/{thesis_id}/outcomes", response_model=dict[str, str])
    def get_thesis_outcomes(thesis_id: UUID) -> dict[str, str]:
        try:
            thesis = orchestrator.get_thesis(thesis_id)
        except ResourceNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        return {"status": thesis.status.value}

    @router.get("/theses/{thesis_id}/versions", response_model=list[ThesisVersionDTO])
    def list_thesis_versions(thesis_id: UUID) -> list[ThesisVersionDTO]:
        try:
            versions = orchestrator.list_thesis_versions(thesis_id)
        except ResourceNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        return [
            ThesisVersionDTO(
                thesis_id=version.thesis_id,
                version_number=version.version_number,
                direction=version.direction,
                confidence=version.confidence,
                thesis_markdown=version.thesis_markdown,
            )
            for version in versions
        ]

    @router.post("/meetings", response_model=MeetingDTO)
    async def create_meeting(request: CreateMeetingRequest) -> MeetingDTO:
        result = orchestrator.create_and_start_meeting(
            constitution_id=request.constitution_id,
            portfolio_id=request.portfolio_id,
            meeting_type=request.meeting_type,
            trigger_type=request.trigger_type,
            participant_ids=request.participant_ids,
        )
        for event in result.events:
            await state.websocket_manager.broadcast(_to_ws_event(event))
        meeting = result.meeting
        return MeetingDTO(
            id=meeting.id,
            constitution_id=meeting.constitution_id,
            portfolio_id=meeting.portfolio_id,
            meeting_type=meeting.meeting_type,
            trigger_type=meeting.trigger_type,
            status=meeting.status.value,
            started_at=meeting.started_at,
            ended_at=meeting.ended_at,
        )

    @router.post("/demo/run", response_model=DemoRunResponse)
    async def run_demo_agent_cycle() -> DemoRunResponse:
        if state.settings.is_production:
            raise HTTPException(
                status_code=403,
                detail="Demo agent cycle is disabled in production environments",
            )
        role_map: dict[str, UUID] = {}
        repository = state.services.meeting_repository
        with repository.session_scope() as session:
            portfolio = session.get(PortfolioModel, demo_portfolio_id)
            if portfolio is None:
                portfolio = PortfolioModel(id=demo_portfolio_id, name="Main")
                session.add(portfolio)

            constitution = session.get(ConstitutionModel, demo_constitution_id)
            if constitution is None:
                constitution = ConstitutionModel(
                    id=demo_constitution_id,
                    version="v1",
                    markdown_content="# Fintra Constitution\n\nDemo runtime constitution.",
                    active=True,
                )
                session.add(constitution)

            for role in demo_roles:
                agent = session.scalar(select(AgentModel).where(AgentModel.name == role))
                if agent is None:
                    agent = AgentModel(id=uuid4(), name=role)
                    session.add(agent)
                    session.flush()
                role_map[role] = agent.id

            meeting = MeetingModel(
                id=uuid4(),
                constitution_id=demo_constitution_id,
                portfolio_id=demo_portfolio_id,
                meeting_type="opportunity",
                trigger_type="manual",
                status=MeetingStatus.IN_PROGRESS,
            )
            session.add(meeting)
            session.flush()

            session.add_all(
                [
                    MeetingParticipantModel(
                        id=uuid4(),
                        meeting_id=meeting.id,
                        agent_id=agent_id,
                    )
                    for agent_id in role_map.values()
                ]
            )
            meeting_id = meeting.id

        stored_meeting = state.services.meeting_repository.get(meeting_id)
        if stored_meeting is None:
            raise HTTPException(status_code=500, detail="Failed to prepare demo meeting runtime")

        scripted_messages: list[tuple[str, str, VoteType | None, int | None]] = [
            (
                "Research Lead",
                "The thesis is positioned for upside based on current evidence.",
                VoteType.BUY,
                78,
            ),
            (
                "Evaluation Lead",
                "Evidence quality is acceptable but requires discipline.",
                VoteType.HOLD,
                64,
            ),
            (
                "Risk Officer",
                "Downside risk is contained but non-trivial.",
                VoteType.SELL,
                61,
            ),
            (
                "Portfolio Manager",
                "Advisory set captured. Hold for operator final decision.",
                None,
                None,
            ),
        ]

        vote_count = 0
        for role, content, vote, confidence in scripted_messages:
            agent_id = role_map[role]
            state.services.meeting_service.append_message(
                meeting_id=stored_meeting.id,
                agent_id=agent_id,
                content=content,
            )
            if vote is not None and confidence is not None:
                state.services.vote_service.cast_vote(
                    meeting_id=stored_meeting.id,
                    agent_id=agent_id,
                    vote=vote,
                    confidence=confidence,
                )
                vote_count += 1

            await state.websocket_manager.broadcast(
                WebSocketEvent(
                    topic="ws.meeting_message",
                    event_name="AgentSpoke",
                    payload={
                        "meeting_id": str(stored_meeting.id),
                        "role": role,
                        "content": content,
                    },
                )
            )

        return DemoRunResponse(
            meeting_id=stored_meeting.id,
            message_count=len(scripted_messages),
            vote_count=vote_count,
        )

    @router.get("/meetings", response_model=list[MeetingDTO])
    def list_meetings() -> list[MeetingDTO]:
        return [
            MeetingDTO(
                id=meeting.id,
                constitution_id=meeting.constitution_id,
                portfolio_id=meeting.portfolio_id,
                meeting_type=meeting.meeting_type,
                trigger_type=meeting.trigger_type,
                status=meeting.status.value,
                started_at=meeting.started_at,
                ended_at=meeting.ended_at,
            )
            for meeting in orchestrator.list_meetings()
        ]

    @router.get("/meetings/{meeting_id}", response_model=MeetingDTO)
    def get_meeting(meeting_id: UUID) -> MeetingDTO:
        try:
            meeting = orchestrator.get_meeting(meeting_id)
        except ResourceNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        return MeetingDTO(
            id=meeting.id,
            constitution_id=meeting.constitution_id,
            portfolio_id=meeting.portfolio_id,
            meeting_type=meeting.meeting_type,
            trigger_type=meeting.trigger_type,
            status=meeting.status.value,
            started_at=meeting.started_at,
            ended_at=meeting.ended_at,
        )

    @router.get("/meetings/{meeting_id}/history", response_model=list[MeetingHistoryEntry])
    def get_meeting_history(meeting_id: UUID) -> list[MeetingHistoryEntry]:
        history = orchestrator.meeting_history(meeting_id)
        messages = history.messages
        votes = history.votes
        decisions = history.decisions

        entries: list[MeetingHistoryEntry] = [
            MeetingHistoryEntry(
                entry_type="message",
                agent_id=message.agent_id,
                content=message.content,
                message_type=message.message_type.value,
            )
            for message in messages
        ]
        entries.extend(
            MeetingHistoryEntry(
                entry_type="vote",
                agent_id=vote.agent_id,
                vote=vote.vote,
                confidence=vote.confidence,
            )
            for vote in votes
        )
        entries.extend(
            MeetingHistoryEntry(
                entry_type="decision",
                decision_type=decision.action,
                confidence=decision.confidence,
                rationale=decision.rationale,
            )
            for decision in decisions
        )
        return entries

    @router.get("/meetings/{meeting_id}/summary", response_model=dict[str, str])
    def get_meeting_summary(meeting_id: UUID) -> dict[str, str]:
        try:
            meeting = orchestrator.get_meeting(meeting_id)
        except ResourceNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        return {"meeting_id": str(meeting.id), "status": meeting.status.value}

    @router.get("/meetings/{meeting_id}/cost", response_model=dict[str, str])
    def get_meeting_cost(meeting_id: UUID) -> dict[str, str]:
        return {
            "meeting_id": str(meeting_id),
            "total_cost": str(orchestrator.meeting_cost(meeting_id)),
        }

    @router.post("/meetings/{meeting_id}/votes", response_model=VoteDTO)
    async def cast_vote(meeting_id: UUID, request: CastVoteRequest) -> VoteDTO:
        result = orchestrator.cast_vote(
            meeting_id=meeting_id,
            agent_id=request.agent_id,
            vote=request.vote,
            confidence=request.confidence,
        )
        for event in result.events:
            await state.websocket_manager.broadcast(_to_ws_event(event))
        vote = result.vote
        return VoteDTO(
            meeting_id=vote.meeting_id,
            agent_id=vote.agent_id,
            vote=vote.vote,
            confidence=vote.confidence,
        )

    @router.post("/meetings/{meeting_id}/decision", response_model=DecisionDTO)
    async def request_portfolio_manager_decision(
        meeting_id: UUID,
        request: RequestDecisionPayload,
    ) -> DecisionDTO:
        try:
            result = orchestrator.create_decision(
                meeting_id=meeting_id,
                thesis_id=request.thesis_id,
                actor_role=request.actor_role,
                decision_type=request.decision_type,
                confidence=request.confidence,
                rationale=request.rationale,
                position_size=request.position_size,
            )
        except ResourceNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error

        for event in result.events:
            await state.websocket_manager.broadcast(_to_ws_event(event))

        decision = result.decision
        return DecisionDTO(
            meeting_id=decision.meeting_id,
            decision_type=decision.action,
            confidence=decision.confidence,
            position_size=decision.position_size,
            rationale=decision.rationale,
            trade_action=None,
            resulting_thesis_status=result.thesis.status,
        )

    @router.get("/meetings/{meeting_id}/report", response_model=ReportDTO)
    def get_meeting_report(meeting_id: UUID) -> ReportDTO:
        try:
            report = orchestrator.get_report_for_meeting(meeting_id)
        except ResourceNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        return ReportDTO(
            id=report.id,
            meeting_id=report.meeting_id,
            current_version=report.current_version,
        )

    @router.get("/reports", response_model=list[ReportDTO])
    def list_reports() -> list[ReportDTO]:
        return [
            ReportDTO(
                id=report.id,
                meeting_id=report.meeting_id,
                current_version=report.current_version,
            )
            for report in orchestrator.list_reports()
        ]

    @router.get("/reports/{report_id}", response_model=ReportDTO)
    def get_report(report_id: UUID) -> ReportDTO:
        try:
            report = orchestrator.get_report(report_id)
        except ResourceNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        return ReportDTO(
            id=report.id,
            meeting_id=report.meeting_id,
            current_version=report.current_version,
        )

    @router.get("/reports/{report_id}/versions", response_model=list[ReportVersionDTO])
    def list_report_versions(report_id: UUID) -> list[ReportVersionDTO]:
        try:
            versions = orchestrator.list_report_versions(report_id)
        except ResourceNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        return [
            ReportVersionDTO(
                report_id=version.report_id,
                version_number=version.version_number,
                markdown_content=version.markdown_content,
                json_content=version.json_content,
            )
            for version in versions
        ]

    @router.get(
        "/reports/{report_id}/versions/{version_number}",
        response_model=ReportVersionDTO,
    )
    def get_report_version(report_id: UUID, version_number: int) -> ReportVersionDTO:
        try:
            version = orchestrator.get_report_version(report_id, version_number)
        except ResourceNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        return ReportVersionDTO(
            report_id=version.report_id,
            version_number=version.version_number,
            markdown_content=version.markdown_content,
            json_content=version.json_content,
        )

    @router.get("/portfolios/{portfolio_id}/positions", response_model=list[PositionDTO])
    def list_positions(portfolio_id: UUID) -> list[PositionDTO]:
        return [
            PositionDTO(
                id=position.id,
                portfolio_id=position.portfolio_id,
                thesis_id=position.thesis_id,
                security_id=position.security_id,
                direction=position.direction.value,
                status=position.status.value,
            )
            for position in orchestrator.list_positions(portfolio_id)
        ]

    @router.get("/portfolios/{portfolio_id}/exposure", response_model=ExposureSnapshotDTO)
    def get_exposure(portfolio_id: UUID) -> ExposureSnapshotDTO:
        snapshot = orchestrator.exposure_snapshot(portfolio_id)
        return ExposureSnapshotDTO(
            portfolio_id=portfolio_id,
            open_positions=snapshot["open_positions"],
            short_positions=snapshot["short_positions"],
            total_positions=snapshot["total_positions"],
        )

    @router.post("/research/sources", response_model=IngestionResultDTO)
    def ingest_research(request: IngestResearchRequest) -> IngestionResultDTO:
        try:
            result = orchestrator.ingest_research(
                source_type=request.source_type,
                title=request.title,
                content=request.content,
                url=request.url,
                publisher=request.publisher,
                trust_score=request.trust_score,
            )
        except ResearchIngestionError as error:
            raise HTTPException(status_code=400, detail=str(error)) from error
        return IngestionResultDTO(
            source=_source_dto(result.source),
            document=_document_dto(result.document),
        )

    @router.get("/research/sources", response_model=list[SourceDTO])
    def list_sources() -> list[SourceDTO]:
        return [_source_dto(source) for source in orchestrator.list_sources()]

    @router.post("/research/facts", response_model=FactDTO)
    def extract_fact(request: ExtractFactRequest) -> FactDTO:
        try:
            fact = orchestrator.extract_fact(
                source_id=request.source_id,
                fact_text=request.fact_text,
                category=request.category,
                extraction_confidence=request.extraction_confidence,
                document_id=request.document_id,
                security_id=request.security_id,
            )
        except ResearchIngestionError as error:
            raise HTTPException(status_code=400, detail=str(error)) from error
        return _fact_dto(fact)

    @router.get("/securities/{security_id}/facts", response_model=list[FactDTO])
    def list_facts(security_id: UUID) -> list[FactDTO]:
        return [_fact_dto(fact) for fact in orchestrator.list_facts_for_security(security_id)]

    @router.post("/research/leads", response_model=LeadDTO)
    def create_lead(request: CreateLeadRequest) -> LeadDTO:
        lead = orchestrator.create_lead(
            source_type=request.source_type,
            title=request.title,
            description=request.description,
            security_id=request.security_id,
            source_quality=request.source_quality,
            novelty=request.novelty,
            impact=request.impact,
            relevance=request.relevance,
            cross_confirmation=request.cross_confirmation,
        )
        return _lead_dto(lead)

    @router.get("/research/leads", response_model=list[LeadDTO])
    def list_leads() -> list[LeadDTO]:
        return [_lead_dto(lead) for lead in orchestrator.list_leads()]

    @router.post("/research/leads/{idea_id}/screen", response_model=LeadDTO)
    def screen_lead(idea_id: UUID, request: ScreenLeadRequest) -> LeadDTO:
        try:
            lead = orchestrator.screen_lead(
                idea_id=idea_id,
                promotion_threshold=request.promotion_threshold,
            )
        except ResourceNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        return _lead_dto(lead)

    @router.post("/research/leads/{idea_id}/promote", response_model=ThesisDTO)
    def promote_lead(idea_id: UUID, request: PromoteLeadRequest) -> ThesisDTO:
        try:
            thesis = orchestrator.promote_lead_to_thesis(
                idea_id=idea_id,
                portfolio_id=request.portfolio_id,
            )
        except ResourceNotFoundError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        return ThesisDTO(
            id=thesis.id,
            portfolio_id=thesis.portfolio_id,
            status=thesis.status,
            current_version=thesis.current_version,
        )

    @router.post("/memory/knowledge", response_model=KnowledgeEntryDTO)
    def record_knowledge(request: RecordKnowledgeRequest) -> KnowledgeEntryDTO:
        entry = orchestrator.record_firm_knowledge(
            category=request.category,
            title=request.title,
            content=request.content,
            creator=request.creator,
            importance=request.importance,
            confidence=request.confidence,
            source=request.source,
            reason=request.reason,
        )
        return _knowledge_dto(entry)

    @router.get("/memory/knowledge", response_model=list[KnowledgeEntryDTO])
    def list_knowledge() -> list[KnowledgeEntryDTO]:
        return [_knowledge_dto(entry) for entry in orchestrator.firm_knowledge()]

    @router.get("/meetings/{meeting_id}/memory", response_model=list[KnowledgeEntryDTO])
    def working_memory(meeting_id: UUID) -> list[KnowledgeEntryDTO]:
        return [_knowledge_dto(entry) for entry in orchestrator.working_memory(meeting_id)]

    @router.post("/tools/invoke", response_model=ToolExecutionResultDTO)
    def invoke_tool(request: InvokeToolRequest) -> ToolExecutionResultDTO:
        try:
            result = orchestrator.invoke_tool(
                role=request.role,
                tool_name=request.tool_name,
                request=request.request,
                meeting_id=request.meeting_id,
                agent_id=request.agent_id,
            )
        except ToolPermissionError as error:
            raise HTTPException(status_code=403, detail=str(error)) from error
        except ToolExecutionError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        return ToolExecutionResultDTO(
            invocation=_invocation_dto(result.invocation),
            response=result.response,
        )

    @router.get("/meetings/{meeting_id}/tools", response_model=list[ToolInvocationDTO])
    def tool_audit(meeting_id: UUID) -> list[ToolInvocationDTO]:
        return [_invocation_dto(inv) for inv in orchestrator.tool_audit(meeting_id)]

    @router.get("/admin/trading", response_model=TradingStatusResponse)
    def trading_status(authorization: str | None = Header(default=None)) -> TradingStatusResponse:
        state.security.enforce(
            authorization,
            action="view_trading_status",
            required_roles=frozenset({"operator"}),
        )
        return TradingStatusResponse(
            live_trading_enabled=state.trading_gate.live_trading_enabled,
            kill_switch_engaged=state.trading_gate.kill_switch.engaged,
        )

    @router.post("/admin/trading/enable", response_model=TradingStatusResponse)
    def enable_live_trading(
        authorization: str | None = Header(default=None),
    ) -> TradingStatusResponse:
        state.security.enforce(
            authorization,
            action="enable_live_trading",
            required_roles=frozenset({"operator"}),
        )
        state.trading_gate.live_trading_enabled = True
        return TradingStatusResponse(
            live_trading_enabled=state.trading_gate.live_trading_enabled,
            kill_switch_engaged=state.trading_gate.kill_switch.engaged,
        )

    @router.post("/admin/trading/disable", response_model=TradingStatusResponse)
    def disable_live_trading(
        authorization: str | None = Header(default=None),
    ) -> TradingStatusResponse:
        state.security.enforce(
            authorization,
            action="disable_live_trading",
            required_roles=frozenset({"operator"}),
        )
        state.trading_gate.live_trading_enabled = False
        return TradingStatusResponse(
            live_trading_enabled=state.trading_gate.live_trading_enabled,
            kill_switch_engaged=state.trading_gate.kill_switch.engaged,
        )

    @router.get("/admin/kill-switch", response_model=KillSwitchStatusResponse)
    def kill_switch_status(
        authorization: str | None = Header(default=None),
    ) -> KillSwitchStatusResponse:
        state.security.enforce(
            authorization,
            action="view_kill_switch",
            required_roles=frozenset({"operator"}),
        )
        return KillSwitchStatusResponse(
            engaged=state.trading_gate.kill_switch.engaged,
            reason=state.trading_gate.kill_switch.reason,
        )

    @router.post("/admin/kill-switch/engage", response_model=KillSwitchStatusResponse)
    def engage_kill_switch(
        request: EngageKillSwitchRequest,
        authorization: str | None = Header(default=None),
    ) -> KillSwitchStatusResponse:
        state.security.enforce(
            authorization,
            action="engage_kill_switch",
            required_roles=frozenset({"operator"}),
        )
        state.trading_gate.kill_switch.engage(request.reason)
        return KillSwitchStatusResponse(
            engaged=state.trading_gate.kill_switch.engaged,
            reason=state.trading_gate.kill_switch.reason,
        )

    @router.post("/admin/kill-switch/reset", response_model=KillSwitchStatusResponse)
    def reset_kill_switch(
        authorization: str | None = Header(default=None),
    ) -> KillSwitchStatusResponse:
        state.security.enforce(
            authorization,
            action="reset_kill_switch",
            required_roles=frozenset({"operator"}),
        )
        state.trading_gate.kill_switch.reset()
        return KillSwitchStatusResponse(
            engaged=state.trading_gate.kill_switch.engaged,
            reason=state.trading_gate.kill_switch.reason,
        )

    @router.get("/admin/audit", response_model=list[AuditRecordResponse])
    def audit_trail(
        limit: int = 100,
        authorization: str | None = Header(default=None),
    ) -> list[AuditRecordResponse]:
        state.security.enforce(
            authorization,
            action="view_audit_trail",
            required_roles=frozenset({"operator"}),
        )
        return [
            AuditRecordResponse(
                timestamp=record.timestamp,
                actor=record.actor,
                action=record.action,
                outcome=record.outcome,
                detail=record.detail,
            )
            for record in state.security.audit.recent(limit)
        ]

    @router.websocket("/ws")
    async def websocket_endpoint(websocket: WebSocket) -> None:
        await state.websocket_manager.connect(websocket)
        try:
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            state.websocket_manager.disconnect(websocket)

    return router
