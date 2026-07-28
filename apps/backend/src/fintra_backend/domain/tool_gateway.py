from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Protocol
from uuid import UUID, uuid4

from fintra_backend.contracts.events import DomainEventName
from fintra_backend.db.models import ToolInvocationModel, ToolPermissionModel
from fintra_backend.db.repositories import (
    ToolInvocationRepository,
    ToolPermissionRepository,
)
from fintra_backend.domain.eventing import EventPublisher
from fintra_backend.domain.types import AgentRole, ToolRiskLevel


class ToolPermissionError(PermissionError):
    """Raised when a role is not permitted to use a tool."""


class ToolExecutionError(RuntimeError):
    """Raised when a tool adapter fails to execute."""


def _as_float(value: object, default: float) -> float:
    if value is None:
        return default
    try:
        return float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default


class ToolAdapter(Protocol):
    name: str
    risk_level: ToolRiskLevel

    def execute(self, request: dict[str, object]) -> dict[str, object]: ...


@dataclass(slots=True)
class NewsSearchAdapter:
    """Deterministic, offline news-search adapter (Level 1 research)."""

    name: str = "news_search"
    risk_level: ToolRiskLevel = ToolRiskLevel.RESEARCH

    def execute(self, request: dict[str, object]) -> dict[str, object]:
        query = str(request.get("query", "")).strip()
        return {
            "query": query,
            "results": [
                {
                    "title": f"Market coverage for {query or 'the requested topic'}",
                    "publisher": "reuters",
                    "trust_score": 90,
                }
            ],
        }


@dataclass(slots=True)
class FilingRetrievalAdapter:
    """Deterministic, offline SEC/EDGAR filing adapter (Level 1 research)."""

    name: str = "filing_retrieval"
    risk_level: ToolRiskLevel = ToolRiskLevel.RESEARCH

    def execute(self, request: dict[str, object]) -> dict[str, object]:
        ticker = str(request.get("ticker", "")).upper()
        filing_type = str(request.get("filing_type", "10-K"))
        return {
            "ticker": ticker,
            "filing_type": filing_type,
            "source": "sec_filing",
            "trust_score": 100,
            "summary": f"{filing_type} filing metadata for {ticker or 'the requested issuer'}.",
        }


@dataclass(slots=True)
class QuantValuationAdapter:
    """Deterministic quant valuation adapter (Level 2 analysis)."""

    name: str = "quant_valuation"
    risk_level: ToolRiskLevel = ToolRiskLevel.ANALYSIS

    def execute(self, request: dict[str, object]) -> dict[str, object]:
        cash_flow = _as_float(request.get("annual_cash_flow"), 0.0)
        discount_rate = _as_float(request.get("discount_rate"), 0.1)
        growth_rate = _as_float(request.get("growth_rate"), 0.02)
        if discount_rate <= growth_rate:
            discount_rate = growth_rate + 0.01
        fair_value = round(cash_flow / (discount_rate - growth_rate), 2)
        return {
            "model": "gordon_growth_dcf",
            "fair_value": fair_value,
            "discount_rate": discount_rate,
            "growth_rate": growth_rate,
        }


# Default role-based permissions (spec 10 Tool Risk Levels & Permissions).
DEFAULT_PERMISSIONS: tuple[tuple[str, str, ToolRiskLevel], ...] = (
    (AgentRole.RESEARCH_LEAD.value, "news_search", ToolRiskLevel.RESEARCH),
    (AgentRole.RESEARCH_LEAD.value, "filing_retrieval", ToolRiskLevel.RESEARCH),
    (AgentRole.EVALUATION_LEAD.value, "news_search", ToolRiskLevel.RESEARCH),
    (AgentRole.EVALUATION_LEAD.value, "quant_valuation", ToolRiskLevel.ANALYSIS),
    (AgentRole.RISK_OFFICER.value, "quant_valuation", ToolRiskLevel.ANALYSIS),
    (AgentRole.PORTFOLIO_MANAGER.value, "news_search", ToolRiskLevel.RESEARCH),
    (AgentRole.PORTFOLIO_MANAGER.value, "quant_valuation", ToolRiskLevel.ANALYSIS),
)


@dataclass(slots=True)
class ToolExecutionResult:
    invocation: ToolInvocationModel
    response: dict[str, object]


@dataclass(slots=True)
class ToolGatewayService:
    permission_repository: ToolPermissionRepository
    invocation_repository: ToolInvocationRepository
    event_publisher: EventPublisher
    adapters: dict[str, ToolAdapter] = field(default_factory=dict)
    default_permissions: set[tuple[str, str]] = field(default_factory=set)

    def register_adapter(self, adapter: ToolAdapter) -> None:
        self.adapters[adapter.name] = adapter

    def load_default_permissions(self) -> None:
        for role, tool_name, _risk_level in DEFAULT_PERMISSIONS:
            self.default_permissions.add((role, tool_name))

    def register_permission(
        self,
        *,
        role: str,
        tool_name: str,
        risk_level: ToolRiskLevel,
    ) -> ToolPermissionModel:
        existing = self.permission_repository.get_for_role_and_tool(role, tool_name)
        if existing is not None:
            return existing
        return self.permission_repository.create(
            ToolPermissionModel(
                id=uuid4(),
                role=role,
                tool_name=tool_name,
                risk_level=risk_level.value,
            )
        )

    def is_permitted(self, *, role: str, tool_name: str) -> bool:
        if (role, tool_name) in self.default_permissions:
            return True
        return self.permission_repository.get_for_role_and_tool(role, tool_name) is not None

    def check_permission(self, *, role: str, tool_name: str) -> None:
        if not self.is_permitted(role=role, tool_name=tool_name):
            raise ToolPermissionError(
                f"Role '{role}' is not permitted to use tool '{tool_name}'"
            )

    def execute(
        self,
        *,
        role: str,
        tool_name: str,
        request: dict[str, object],
        meeting_id: UUID | None = None,
        agent_id: UUID | None = None,
    ) -> ToolExecutionResult:
        self.check_permission(role=role, tool_name=tool_name)
        adapter = self.adapters.get(tool_name)
        if adapter is None:
            raise ToolExecutionError(f"No adapter registered for tool '{tool_name}'")

        started = time.perf_counter()
        error: str | None = None
        response: dict[str, object] = {}
        try:
            response = adapter.execute(request)
            status = "success"
        except Exception as exc:  # noqa: BLE001 - failures are recorded in the audit trail
            status = "failure"
            error = str(exc)
        latency_ms = int((time.perf_counter() - started) * 1000)

        invocation = self.invocation_repository.create(
            ToolInvocationModel(
                id=uuid4(),
                tool_name=tool_name,
                role=role,
                risk_level=adapter.risk_level.value,
                meeting_id=meeting_id,
                agent_id=agent_id,
                request_payload=request,
                response_payload=response,
                status=status,
                error=error,
                latency_ms=latency_ms,
            )
        )
        self.event_publisher.publish(
            domain_event_name=DomainEventName.TOOL_INVOKED,
            aggregate_type="tool_invocation",
            aggregate_id=invocation.id,
            payload={
                "tool_name": tool_name,
                "role": role,
                "status": status,
                "latency_ms": latency_ms,
            },
        )
        if status == "failure":
            raise ToolExecutionError(error or f"Tool '{tool_name}' failed")
        return ToolExecutionResult(invocation=invocation, response=response)

    def audit_trail(self, meeting_id: UUID) -> list[ToolInvocationModel]:
        return self.invocation_repository.list_for_meeting(meeting_id)


def build_default_tool_gateway(
    permission_repository: ToolPermissionRepository,
    invocation_repository: ToolInvocationRepository,
    event_publisher: EventPublisher,
) -> ToolGatewayService:
    gateway = ToolGatewayService(
        permission_repository=permission_repository,
        invocation_repository=invocation_repository,
        event_publisher=event_publisher,
    )
    gateway.register_adapter(NewsSearchAdapter())
    gateway.register_adapter(FilingRetrievalAdapter())
    gateway.register_adapter(QuantValuationAdapter())
    gateway.load_default_permissions()
    return gateway
