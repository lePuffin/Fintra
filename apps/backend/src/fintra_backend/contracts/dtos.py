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