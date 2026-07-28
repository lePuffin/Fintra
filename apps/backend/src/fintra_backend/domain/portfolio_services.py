from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from fintra_backend.contracts.enums import DecisionType, ThesisStatus, TradeAction
from fintra_backend.contracts.events import DomainEventName
from fintra_backend.db.models import ExecutionModel, OrderModel, PositionModel, ThesisModel
from fintra_backend.db.repositories import (
    ExecutionRepository,
    OrderRepository,
    PositionRepository,
    ThesisRepository,
)
from fintra_backend.domain.broker import BrokerMode, TradingEnablementGate
from fintra_backend.domain.eventing import (
    EventPublisher,
    build_portfolio_event_payload,
    build_trade_event_payload,
)
from fintra_backend.domain.services import DomainRuleViolation, ThesisService
from fintra_backend.domain.types import PositionDirection, PositionStatus


@dataclass(slots=True)
class GovernanceService:
    def ensure_portfolio_manager_execution(self, actor_role: str) -> None:
        if actor_role != "Portfolio Manager":
            raise DomainRuleViolation("Only the Portfolio Manager may authorize execution")

    def ensure_chairman_cannot_trade(self, actor_role: str) -> None:
        if actor_role == "Chairman Agent":
            raise DomainRuleViolation("Chairman Agent may not execute portfolio changes")

    def ensure_monitoring_action_allowed(self, *, decision_type: DecisionType, critical_mode: bool) -> None:
        if decision_type not in {DecisionType.SELL, DecisionType.COVER, DecisionType.HOLD}:
            raise DomainRuleViolation("Monitoring may not open or increase positions")
        if decision_type in {DecisionType.SELL, DecisionType.COVER} and not critical_mode:
            raise DomainRuleViolation("Monitoring reductions and closes require critical conditions")


@dataclass(slots=True)
class PortfolioService:
    position_repository: PositionRepository
    thesis_repository: ThesisRepository
    thesis_service: ThesisService
    event_publisher: EventPublisher

    def open_long(
        self,
        *,
        portfolio_id: UUID,
        thesis: ThesisModel,
        security_id: UUID,
        quantity: Decimal,
        price: Decimal,
    ) -> PositionModel:
        thesis = self.thesis_service.transition_status(thesis, ThesisStatus.ACTIVE)
        position = self.position_repository.create(
            PositionModel(
                id=uuid4(),
                portfolio_id=portfolio_id,
                thesis_id=thesis.id,
                security_id=security_id,
                direction=PositionDirection.LONG,
                status=PositionStatus.OPEN,
            )
        )
        self._publish_portfolio_event(
            domain_event_name=DomainEventName.PORTFOLIO_POSITION_OPENED,
            position=position,
            decision_type=DecisionType.BUY,
            trade_action=TradeAction.BUY,
            resulting_thesis_status=ThesisStatus.ACTIVE,
            quantity=quantity,
            price=price,
        )
        return position

    def increase_long(self, *, position: PositionModel, quantity: Decimal, price: Decimal) -> PositionModel:
        self._ensure_direction(position, PositionDirection.LONG)
        updated = self.position_repository.update(position)
        self._publish_portfolio_event(
            domain_event_name=DomainEventName.PORTFOLIO_POSITION_INCREASED,
            position=updated,
            decision_type=DecisionType.BUY,
            trade_action=TradeAction.BUY,
            resulting_thesis_status=ThesisStatus.ACTIVE,
            quantity=quantity,
            price=price,
        )
        return updated

    def reduce_long(self, *, position: PositionModel, quantity: Decimal, price: Decimal) -> PositionModel:
        self._ensure_direction(position, PositionDirection.LONG)
        position.status = PositionStatus.REDUCING
        updated = self.position_repository.update(position)
        self._publish_portfolio_event(
            domain_event_name=DomainEventName.PORTFOLIO_POSITION_REDUCED,
            position=updated,
            decision_type=DecisionType.SELL,
            trade_action=TradeAction.SELL,
            resulting_thesis_status=ThesisStatus.ACTIVE,
            quantity=quantity,
            price=price,
        )
        return updated

    def close_long(self, *, position: PositionModel, thesis: ThesisModel, quantity: Decimal, price: Decimal) -> PositionModel:
        self._ensure_direction(position, PositionDirection.LONG)
        thesis = self.thesis_service.transition_status(thesis, ThesisStatus.CLOSED)
        position.status = PositionStatus.CLOSED
        updated = self.position_repository.update(position)
        self._publish_portfolio_event(
            domain_event_name=DomainEventName.PORTFOLIO_POSITION_CLOSED,
            position=updated,
            decision_type=DecisionType.SELL,
            trade_action=TradeAction.SELL,
            resulting_thesis_status=thesis.status,
            quantity=quantity,
            price=price,
        )
        return updated

    def open_short(
        self,
        *,
        portfolio_id: UUID,
        thesis: ThesisModel,
        security_id: UUID,
        quantity: Decimal,
        price: Decimal,
    ) -> PositionModel:
        thesis = self.thesis_service.transition_status(thesis, ThesisStatus.ACTIVE)
        position = self.position_repository.create(
            PositionModel(
                id=uuid4(),
                portfolio_id=portfolio_id,
                thesis_id=thesis.id,
                security_id=security_id,
                direction=PositionDirection.SHORT,
                status=PositionStatus.OPEN,
            )
        )
        self._publish_portfolio_event(
            domain_event_name=DomainEventName.PORTFOLIO_POSITION_OPENED,
            position=position,
            decision_type=DecisionType.SHORT,
            trade_action=TradeAction.SHORT,
            resulting_thesis_status=ThesisStatus.ACTIVE,
            quantity=quantity,
            price=price,
        )
        return position

    def increase_short(self, *, position: PositionModel, quantity: Decimal, price: Decimal) -> PositionModel:
        self._ensure_direction(position, PositionDirection.SHORT)
        updated = self.position_repository.update(position)
        self._publish_portfolio_event(
            domain_event_name=DomainEventName.PORTFOLIO_POSITION_INCREASED,
            position=updated,
            decision_type=DecisionType.SHORT,
            trade_action=TradeAction.SHORT,
            resulting_thesis_status=ThesisStatus.ACTIVE,
            quantity=quantity,
            price=price,
        )
        return updated

    def reduce_short(self, *, position: PositionModel, quantity: Decimal, price: Decimal) -> PositionModel:
        self._ensure_direction(position, PositionDirection.SHORT)
        position.status = PositionStatus.REDUCING
        updated = self.position_repository.update(position)
        self._publish_portfolio_event(
            domain_event_name=DomainEventName.PORTFOLIO_POSITION_REDUCED,
            position=updated,
            decision_type=DecisionType.COVER,
            trade_action=TradeAction.COVER,
            resulting_thesis_status=ThesisStatus.ACTIVE,
            quantity=quantity,
            price=price,
        )
        return updated

    def cover_short(self, *, position: PositionModel, thesis: ThesisModel, quantity: Decimal, price: Decimal) -> PositionModel:
        self._ensure_direction(position, PositionDirection.SHORT)
        thesis = self.thesis_service.transition_status(thesis, ThesisStatus.CLOSED)
        position.status = PositionStatus.CLOSED
        updated = self.position_repository.update(position)
        self._publish_portfolio_event(
            domain_event_name=DomainEventName.PORTFOLIO_POSITION_CLOSED,
            position=updated,
            decision_type=DecisionType.COVER,
            trade_action=TradeAction.COVER,
            resulting_thesis_status=thesis.status,
            quantity=quantity,
            price=price,
        )
        return updated

    def monitor_position(self, *, position: PositionModel) -> PositionModel:
        position.status = PositionStatus.MONITORING
        updated = self.position_repository.update(position)
        self._publish_portfolio_event(
            domain_event_name=DomainEventName.PORTFOLIO_POSITION_MONITORED,
            position=updated,
            decision_type=DecisionType.HOLD,
            trade_action=None,
            resulting_thesis_status=ThesisStatus.ACTIVE,
            quantity=None,
            price=None,
        )
        return updated

    def exposure_snapshot(self, portfolio_id: UUID) -> dict[str, int]:
        positions = self.position_repository.list_for_portfolio(portfolio_id)
        open_count = sum(1 for position in positions if position.status is not PositionStatus.CLOSED)
        short_count = sum(1 for position in positions if position.direction is PositionDirection.SHORT)
        return {
            "open_positions": open_count,
            "short_positions": short_count,
            "total_positions": len(positions),
        }

    def _publish_portfolio_event(
        self,
        *,
        domain_event_name: DomainEventName,
        position: PositionModel,
        decision_type: DecisionType,
        trade_action: TradeAction | None,
        resulting_thesis_status: ThesisStatus,
        quantity: Decimal | None,
        price: Decimal | None,
    ) -> None:
        correlation_id = uuid4()
        self.event_publisher.publish(
            domain_event_name=domain_event_name,
            aggregate_type="position",
            aggregate_id=position.id,
            payload=build_portfolio_event_payload(
                thesis_id=position.thesis_id,
                portfolio_id=position.portfolio_id,
                position_id=position.id,
                decision_type=decision_type.value,
                trade_action=trade_action.value if trade_action is not None else None,
                resulting_thesis_status=resulting_thesis_status.value,
                quantity=quantity,
                price=price,
                correlation_id=correlation_id,
                causation_id=correlation_id,
                trace_id=correlation_id,
            ),
        )

    @staticmethod
    def _ensure_direction(position: PositionModel, direction: PositionDirection) -> None:
        if position.direction is not direction:
            raise DomainRuleViolation(f"Position direction must be {direction.value}")


@dataclass(slots=True)
class ExecutionService:
    governance_service: GovernanceService
    order_repository: OrderRepository
    execution_repository: ExecutionRepository
    event_publisher: EventPublisher
    enablement_gate: TradingEnablementGate | None = None
    broker_mode: BrokerMode = BrokerMode.PAPER

    def submit_order(
        self,
        *,
        actor_role: str,
        broker_account_id: UUID,
        position: PositionModel,
        decision_type: DecisionType,
        trade_action: TradeAction,
        quantity: Decimal,
        order_type: str,
    ) -> OrderModel:
        self.governance_service.ensure_chairman_cannot_trade(actor_role)
        self.governance_service.ensure_portfolio_manager_execution(actor_role)
        if self.enablement_gate is not None:
            self.enablement_gate.ensure_can_trade(self.broker_mode)

        order = self.order_repository.create(
            OrderModel(
                id=uuid4(),
                broker_account_id=broker_account_id,
                position_id=position.id,
                action=trade_action,
                quantity=quantity,
                order_type=order_type,
                status="submitted",
            )
        )
        correlation_id = uuid4()
        self.event_publisher.publish(
            domain_event_name=DomainEventName.TRADE_SUBMITTED,
            aggregate_type="order",
            aggregate_id=order.id,
            payload=build_trade_event_payload(
                order_id=order.id,
                thesis_id=position.thesis_id,
                portfolio_id=position.portfolio_id,
                decision_type=decision_type.value,
                trade_action=trade_action.value,
                resulting_thesis_status=ThesisStatus.ACTIVE.value,
                quantity=quantity,
                price=None,
                execution_status="submitted",
                correlation_id=correlation_id,
                causation_id=correlation_id,
                trace_id=correlation_id,
            ),
        )
        return order

    def record_fill(
        self, *, order: OrderModel, position: PositionModel, price: Decimal
    ) -> ExecutionModel:
        order.status = "filled"
        self.order_repository.update(order)
        execution = self.execution_repository.create(
            ExecutionModel(
                id=uuid4(),
                order_id=order.id,
                quantity=order.quantity,
                execution_price=price,
                executed_at=datetime.now(UTC),
            )
        )
        correlation_id = uuid4()
        self.event_publisher.publish(
            domain_event_name=DomainEventName.TRADE_EXECUTED,
            aggregate_type="order",
            aggregate_id=order.id,
            payload=build_trade_event_payload(
                order_id=order.id,
                thesis_id=position.thesis_id,
                portfolio_id=position.portfolio_id,
                decision_type=DecisionType.BUY.value,
                trade_action=order.action.value,
                resulting_thesis_status=ThesisStatus.ACTIVE.value,
                quantity=order.quantity,
                price=price,
                execution_status="filled",
                correlation_id=order.id,
                causation_id=correlation_id,
                trace_id=correlation_id,
            ),
        )
        return execution

    def reject_order(self, *, order: OrderModel, position: PositionModel) -> OrderModel:
        order.status = "rejected"
        updated = self.order_repository.update(order)
        correlation_id = uuid4()
        self.event_publisher.publish(
            domain_event_name=DomainEventName.TRADE_REJECTED,
            aggregate_type="order",
            aggregate_id=order.id,
            payload=build_trade_event_payload(
                order_id=order.id,
                thesis_id=position.thesis_id,
                portfolio_id=position.portfolio_id,
                decision_type=DecisionType.BUY.value,
                trade_action=order.action.value,
                resulting_thesis_status=ThesisStatus.UNDER_REVIEW.value,
                quantity=order.quantity,
                price=None,
                execution_status="rejected",
                correlation_id=correlation_id,
                causation_id=correlation_id,
                trace_id=correlation_id,
            ),
        )
        return updated