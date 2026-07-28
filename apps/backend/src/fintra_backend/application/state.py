from __future__ import annotations

from dataclasses import dataclass

from fintra_backend.db.repositories import (
    AgentCostRepository,
    DecisionRepository,
    DocumentRepository,
    EventRepository,
    ExecutionRepository,
    FactGraphEdgeRepository,
    FactRepository,
    IdeaRepository,
    KnowledgeEntryRepository,
    MeetingCostRepository,
    MeetingMessageRepository,
    MeetingParticipantRepository,
    MeetingRepository,
    OrderRepository,
    PositionRepository,
    ReportRepository,
    SourceRepository,
    ThesisMemoryRepository,
    ThesisRepository,
    ThesisVersionRepository,
    ToolInvocationRepository,
    ToolPermissionRepository,
    ToolTraceRepository,
    VoteRepository,
)
from fintra_backend.db.session import create_session_factory
from fintra_backend.domain.eventing import EventPublisher
from fintra_backend.domain.memory import MemoryService
from fintra_backend.domain.observability import ObservabilityService
from fintra_backend.domain.portfolio_services import (
    ExecutionService,
    GovernanceService,
    PortfolioService,
)
from fintra_backend.domain.reporting import ReportService
from fintra_backend.domain.research import ResearchIngestionService
from fintra_backend.domain.services import (
    DecisionService,
    MeetingService,
    ThesisService,
    VoteService,
)
from fintra_backend.domain.tool_gateway import ToolGatewayService, build_default_tool_gateway
from fintra_backend.foundation.settings import Settings
from fintra_backend.foundation.telemetry import create_langfuse_exporter


@dataclass(slots=True)
class ApplicationServices:
    thesis_repository: ThesisRepository
    thesis_version_repository: ThesisVersionRepository
    meeting_repository: MeetingRepository
    participant_repository: MeetingParticipantRepository
    message_repository: MeetingMessageRepository
    vote_repository: VoteRepository
    decision_repository: DecisionRepository
    position_repository: PositionRepository
    report_repository: ReportRepository
    event_repository: EventRepository
    source_repository: SourceRepository
    document_repository: DocumentRepository
    fact_repository: FactRepository
    idea_repository: IdeaRepository
    knowledge_repository: KnowledgeEntryRepository
    thesis_memory_repository: ThesisMemoryRepository
    fact_graph_repository: FactGraphEdgeRepository
    tool_permission_repository: ToolPermissionRepository
    tool_invocation_repository: ToolInvocationRepository
    thesis_service: ThesisService
    meeting_service: MeetingService
    vote_service: VoteService
    decision_service: DecisionService
    portfolio_service: PortfolioService
    execution_service: ExecutionService
    report_service: ReportService
    observability_service: ObservabilityService
    research_service: ResearchIngestionService
    memory_service: MemoryService
    tool_gateway_service: ToolGatewayService
    event_publisher: EventPublisher


def build_application_services(
    database_url: str = "sqlite:///./data/fintra.db",
    settings: Settings | None = None,
) -> ApplicationServices:
    session_factory = create_session_factory(database_url)

    thesis_repository = ThesisRepository(session_factory)
    thesis_version_repository = ThesisVersionRepository(session_factory)
    meeting_repository = MeetingRepository(session_factory)
    participant_repository = MeetingParticipantRepository(session_factory)
    message_repository = MeetingMessageRepository(session_factory)
    vote_repository = VoteRepository(session_factory)
    decision_repository = DecisionRepository(session_factory)
    position_repository = PositionRepository(session_factory)
    order_repository = OrderRepository(session_factory)
    execution_repository = ExecutionRepository(session_factory)
    report_repository = ReportRepository(session_factory)
    event_repository = EventRepository(session_factory)
    tool_trace_repository = ToolTraceRepository(session_factory)
    agent_cost_repository = AgentCostRepository(session_factory)
    meeting_cost_repository = MeetingCostRepository(session_factory)
    source_repository = SourceRepository(session_factory)
    document_repository = DocumentRepository(session_factory)
    fact_repository = FactRepository(session_factory)
    idea_repository = IdeaRepository(session_factory)
    knowledge_repository = KnowledgeEntryRepository(session_factory)
    thesis_memory_repository = ThesisMemoryRepository(session_factory)
    fact_graph_repository = FactGraphEdgeRepository(session_factory)
    tool_permission_repository = ToolPermissionRepository(session_factory)
    tool_invocation_repository = ToolInvocationRepository(session_factory)

    event_publisher = EventPublisher(event_repository)
    thesis_service = ThesisService(thesis_repository, thesis_version_repository)
    meeting_service = MeetingService(
        meeting_repository,
        participant_repository,
        message_repository,
    )
    vote_service = VoteService(vote_repository)
    decision_service = DecisionService(decision_repository, thesis_service, meeting_service)
    portfolio_service = PortfolioService(
        position_repository,
        thesis_repository,
        thesis_service,
        event_publisher,
    )
    execution_service = ExecutionService(
        GovernanceService(),
        order_repository,
        execution_repository,
        event_publisher,
    )
    report_service = ReportService(report_repository)
    runtime_exporter = create_langfuse_exporter(settings) if settings is not None else None
    observability_service = ObservabilityService(
        tool_trace_repository,
        agent_cost_repository,
        meeting_cost_repository,
        runtime_exporter,
    )
    research_service = ResearchIngestionService(
        source_repository=source_repository,
        document_repository=document_repository,
        fact_repository=fact_repository,
        idea_repository=idea_repository,
        event_publisher=event_publisher,
    )
    memory_service = MemoryService(
        knowledge_repository=knowledge_repository,
        thesis_memory_repository=thesis_memory_repository,
        fact_graph_repository=fact_graph_repository,
        event_publisher=event_publisher,
    )
    tool_gateway_service = build_default_tool_gateway(
        tool_permission_repository,
        tool_invocation_repository,
        event_publisher,
    )

    return ApplicationServices(
        thesis_repository=thesis_repository,
        thesis_version_repository=thesis_version_repository,
        meeting_repository=meeting_repository,
        participant_repository=participant_repository,
        message_repository=message_repository,
        vote_repository=vote_repository,
        decision_repository=decision_repository,
        position_repository=position_repository,
        report_repository=report_repository,
        event_repository=event_repository,
        source_repository=source_repository,
        document_repository=document_repository,
        fact_repository=fact_repository,
        idea_repository=idea_repository,
        knowledge_repository=knowledge_repository,
        thesis_memory_repository=thesis_memory_repository,
        fact_graph_repository=fact_graph_repository,
        tool_permission_repository=tool_permission_repository,
        tool_invocation_repository=tool_invocation_repository,
        thesis_service=thesis_service,
        meeting_service=meeting_service,
        vote_service=vote_service,
        decision_service=decision_service,
        portfolio_service=portfolio_service,
        execution_service=execution_service,
        report_service=report_service,
        observability_service=observability_service,
        research_service=research_service,
        memory_service=memory_service,
        tool_gateway_service=tool_gateway_service,
        event_publisher=event_publisher,
    )
