from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from fintra_backend.contracts.enums import DecisionType, ThesisStatus, TradeAction, VoteType
from fintra_backend.contracts.events import ApiEventName


class ContractModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ThesisDTO(ContractModel):
    id: UUID
    portfolio_id: UUID
    status: ThesisStatus
    current_version: int


class MeetingDTO(ContractModel):
    id: UUID
    constitution_id: UUID
    portfolio_id: UUID
    meeting_type: str
    trigger_type: str
    status: str
    started_at: datetime | None = None
    ended_at: datetime | None = None


class VoteDTO(ContractModel):
    meeting_id: UUID
    agent_id: UUID
    vote: VoteType
    confidence: int = Field(ge=0, le=100)


class DecisionDTO(ContractModel):
    meeting_id: UUID
    decision_type: DecisionType
    confidence: int = Field(ge=0, le=100)
    position_size: Decimal | None = None
    rationale: str
    trade_action: TradeAction | None = None
    resulting_thesis_status: ThesisStatus


class PortfolioEventDTO(ContractModel):
    event_id: UUID
    event_type: ApiEventName
    thesis_id: UUID
    portfolio_id: UUID
    position_id: UUID
    decision_type: DecisionType
    trade_action: TradeAction | None = None
    resulting_thesis_status: ThesisStatus
    quantity: Decimal | None = None
    price: Decimal | None = None
    timestamp: datetime


class BrokerEventDTO(ContractModel):
    event_id: UUID
    event_type: ApiEventName
    order_id: UUID | None = None
    thesis_id: UUID | None = None
    portfolio_id: UUID | None = None
    broker_account_id: UUID | None = None
    decision_type: DecisionType | None = None
    trade_action: TradeAction | None = None
    resulting_thesis_status: ThesisStatus | None = None
    quantity: Decimal | None = None
    price: Decimal | None = None
    broker_status: str
    timestamp: datetime


class ReportDTO(ContractModel):
    id: UUID
    meeting_id: UUID
    current_version: int


class ReportVersionDTO(ContractModel):
    report_id: UUID
    version_number: int
    markdown_content: str
    json_content: dict[str, object]


class PositionDTO(ContractModel):
    id: UUID
    portfolio_id: UUID
    thesis_id: UUID
    security_id: UUID
    direction: str
    status: str


class ExposureSnapshotDTO(ContractModel):
    portfolio_id: UUID
    open_positions: int
    short_positions: int
    total_positions: int


class SourceDTO(ContractModel):
    id: UUID
    source_type: str
    title: str
    url: str | None = None
    publisher: str | None = None
    trust_score: int


class DocumentDTO(ContractModel):
    id: UUID
    source_id: UUID
    lifecycle_state: str
    content: str


class IngestionResultDTO(ContractModel):
    source: SourceDTO
    document: DocumentDTO


class FactDTO(ContractModel):
    id: UUID
    source_id: UUID
    document_id: UUID | None = None
    security_id: UUID | None = None
    fact_text: str
    category: str
    confidence: int
    trust_score: int
    version: int


class LeadDTO(ContractModel):
    id: UUID
    source_type: str
    title: str
    description: str
    status: str
    discovery_score: int
    security_id: UUID | None = None
    thesis_id: UUID | None = None


class KnowledgeEntryDTO(ContractModel):
    id: UUID
    scope: str
    category: str
    title: str
    content: str
    importance: int
    confidence: int
    creator: str
    meeting_id: UUID | None = None


class ToolInvocationDTO(ContractModel):
    id: UUID
    tool_name: str
    role: str
    risk_level: str
    status: str
    latency_ms: int
    meeting_id: UUID | None = None
    agent_id: UUID | None = None


class ToolExecutionResultDTO(ContractModel):
    invocation: ToolInvocationDTO
    response: dict[str, object]