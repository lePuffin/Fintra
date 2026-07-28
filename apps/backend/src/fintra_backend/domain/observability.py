from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol
from uuid import UUID, uuid4

from fintra_backend.db.models import AgentCostModel, MeetingCostModel, ToolTraceModel
from fintra_backend.db.repositories import (
    AgentCostRepository,
    MeetingCostRepository,
    ToolTraceRepository,
)


class RuntimeEventExporter(Protocol):
    def record_runtime_event(self, *, name: str, payload: dict[str, object]) -> None: ...


@dataclass(slots=True)
class ObservabilityService:
    tool_trace_repository: ToolTraceRepository
    agent_cost_repository: AgentCostRepository
    meeting_cost_repository: MeetingCostRepository
    runtime_exporter: RuntimeEventExporter | None = None

    def record_tool_trace(
        self,
        *,
        meeting_id: UUID,
        agent_id: UUID,
        tool_name: str,
    ) -> ToolTraceModel:
        recorded = self.tool_trace_repository.create(
            ToolTraceModel(
                id=uuid4(),
                meeting_id=meeting_id,
                agent_id=agent_id,
                tool_name=tool_name,
            )
        )
        if self.runtime_exporter is not None:
            self.runtime_exporter.record_runtime_event(
                name="tool.trace",
                payload={
                    "meeting_id": str(meeting_id),
                    "agent_id": str(agent_id),
                    "tool_name": tool_name,
                },
            )
        return recorded

    def record_agent_cost(
        self,
        *,
        meeting_id: UUID,
        agent_id: UUID,
        model_name: str,
        model_version: str,
        input_tokens: int,
        output_tokens: int,
        cost: Decimal,
        duration_ms: int,
    ) -> AgentCostModel:
        recorded = self.agent_cost_repository.create(
            AgentCostModel(
                id=uuid4(),
                meeting_id=meeting_id,
                agent_id=agent_id,
                model_name=model_name,
                model_version=model_version,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cost=cost,
                duration_ms=duration_ms,
            )
        )
        self._refresh_meeting_cost(meeting_id)
        if self.runtime_exporter is not None:
            self.runtime_exporter.record_runtime_event(
                name="agent.cost",
                payload={
                    "meeting_id": str(meeting_id),
                    "agent_id": str(agent_id),
                    "model_name": model_name,
                    "model_version": model_version,
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "cost": str(cost),
                    "duration_ms": duration_ms,
                },
            )
        return recorded

    def meeting_cost(self, meeting_id: UUID) -> Decimal:
        meeting_cost = self.meeting_cost_repository.get_for_meeting(meeting_id)
        if meeting_cost is None:
            return Decimal("0")
        return meeting_cost.total_cost

    def cost_by_agent(self, meeting_id: UUID) -> dict[UUID, Decimal]:
        totals: dict[UUID, Decimal] = {}
        for cost in self.agent_cost_repository.list_for_meeting(meeting_id):
            totals[cost.agent_id] = totals.get(cost.agent_id, Decimal("0")) + cost.cost
        return totals

    def tool_traces(self, meeting_id: UUID) -> list[ToolTraceModel]:
        return self.tool_trace_repository.list_for_meeting(meeting_id)

    def _refresh_meeting_cost(self, meeting_id: UUID) -> None:
        total = sum(
            (cost.cost for cost in self.agent_cost_repository.list_for_meeting(meeting_id)),
            Decimal("0"),
        )
        self.meeting_cost_repository.upsert(
            MeetingCostModel(id=uuid4(), meeting_id=meeting_id, total_cost=total)
        )
