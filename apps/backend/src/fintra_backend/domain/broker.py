from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from enum import StrEnum
from typing import Protocol
from uuid import UUID, uuid4


class BrokerMode(StrEnum):
    PAPER = "paper"
    LIVE = "live"


class OrderState(StrEnum):
    ACCEPTED = "accepted"
    FILLED = "filled"
    REJECTED = "rejected"


class BrokerError(RuntimeError):
    """Base error for broker interactions."""


class TradingEnablementError(BrokerError):
    """Raised when live trading is attempted while disabled."""


class KillSwitchEngagedError(BrokerError):
    """Raised when any trading is attempted while the kill-switch is engaged."""


class BrokerConnectionError(BrokerError):
    """Raised when the live broker is unreachable or disconnected."""


@dataclass(slots=True, frozen=True)
class OrderRequest:
    security_id: UUID
    action: str
    quantity: Decimal
    order_type: str = "market"
    limit_price: Decimal | None = None


@dataclass(slots=True, frozen=True)
class BrokerFill:
    broker_order_id: UUID
    security_id: UUID
    state: OrderState
    filled_quantity: Decimal
    price: Decimal | None
    reason: str | None = None


class BrokerAdapter(Protocol):
    mode: BrokerMode

    def place_order(self, request: OrderRequest) -> BrokerFill: ...

    def get_fill(self, broker_order_id: UUID) -> BrokerFill | None: ...


@dataclass(slots=True)
class PaperBrokerAdapter:
    """Deterministic, offline paper-trading broker for simulation and tests."""

    reference_prices: dict[UUID, Decimal] = field(default_factory=dict)
    reject_securities: set[UUID] = field(default_factory=set)
    mode: BrokerMode = BrokerMode.PAPER
    _fills: dict[UUID, BrokerFill] = field(default_factory=dict)

    def set_reference_price(self, security_id: UUID, price: Decimal) -> None:
        self.reference_prices[security_id] = price

    def place_order(self, request: OrderRequest) -> BrokerFill:
        broker_order_id = uuid4()
        if request.security_id in self.reject_securities:
            fill = BrokerFill(
                broker_order_id=broker_order_id,
                security_id=request.security_id,
                state=OrderState.REJECTED,
                filled_quantity=Decimal("0"),
                price=None,
                reason="rejected_by_broker",
            )
        else:
            price = request.limit_price or self.reference_prices.get(
                request.security_id, Decimal("100")
            )
            fill = BrokerFill(
                broker_order_id=broker_order_id,
                security_id=request.security_id,
                state=OrderState.FILLED,
                filled_quantity=request.quantity,
                price=price,
            )
        self._fills[broker_order_id] = fill
        return fill

    def get_fill(self, broker_order_id: UUID) -> BrokerFill | None:
        return self._fills.get(broker_order_id)


class BrokerClient(Protocol):
    """Transport contract a real brokerage integration must satisfy."""

    def submit(self, request: OrderRequest) -> BrokerFill: ...

    def fetch(self, broker_order_id: UUID) -> BrokerFill | None: ...


@dataclass(slots=True)
class LiveBrokerAdapter:
    """Live-trading broker adapter that delegates to an injected brokerage client.

    The adapter refuses to transact while disconnected so connectivity loss surfaces
    as an explicit, auditable failure instead of a silent drop.
    """

    client: BrokerClient
    connected: bool = True
    disconnect_reason: str | None = None
    mode: BrokerMode = BrokerMode.LIVE

    def mark_connected(self) -> None:
        self.connected = True
        self.disconnect_reason = None

    def mark_disconnected(self, reason: str) -> None:
        self.connected = False
        self.disconnect_reason = reason

    def _ensure_connected(self) -> None:
        if not self.connected:
            raise BrokerConnectionError(
                self.disconnect_reason or "Live broker is not connected"
            )

    def place_order(self, request: OrderRequest) -> BrokerFill:
        self._ensure_connected()
        return self.client.submit(request)

    def get_fill(self, broker_order_id: UUID) -> BrokerFill | None:
        self._ensure_connected()
        return self.client.fetch(broker_order_id)


@dataclass(slots=True)
class KillSwitch:
    """Runtime kill-switch that halts all trading when engaged."""

    engaged: bool = False
    reason: str | None = None

    def engage(self, reason: str) -> None:
        self.engaged = True
        self.reason = reason

    def reset(self) -> None:
        self.engaged = False
        self.reason = None


@dataclass(slots=True)
class TradingEnablementGate:
    """Guards the live-execution path with a kill-switch and enablement flag."""

    live_trading_enabled: bool
    kill_switch: KillSwitch = field(default_factory=KillSwitch)

    def ensure_can_trade(self, mode: BrokerMode) -> None:
        if self.kill_switch.engaged:
            raise KillSwitchEngagedError(
                self.kill_switch.reason or "Trading halted by kill-switch"
            )
        if mode is BrokerMode.LIVE and not self.live_trading_enabled:
            raise TradingEnablementError("Live trading is not enabled in this environment")


@dataclass(slots=True, frozen=True)
class InternalOrderView:
    order_id: UUID
    security_id: UUID
    quantity: Decimal


@dataclass(slots=True, frozen=True)
class ReconciliationDiscrepancy:
    order_id: UUID
    reason: str
    expected: str
    actual: str


@dataclass(slots=True, frozen=True)
class ReconciliationReport:
    matched: int
    discrepancies: tuple[ReconciliationDiscrepancy, ...]

    @property
    def is_clean(self) -> bool:
        return not self.discrepancies


@dataclass(slots=True)
class ReconciliationService:
    """Compares internal order intent against broker-reported fills."""

    def reconcile(
        self,
        *,
        internal_orders: list[InternalOrderView],
        broker_fills: dict[UUID, BrokerFill],
    ) -> ReconciliationReport:
        matched = 0
        discrepancies: list[ReconciliationDiscrepancy] = []
        for order in internal_orders:
            fill = broker_fills.get(order.order_id)
            if fill is None:
                discrepancies.append(
                    ReconciliationDiscrepancy(
                        order_id=order.order_id,
                        reason="missing_broker_fill",
                        expected=str(order.quantity),
                        actual="none",
                    )
                )
                continue
            if fill.state is OrderState.REJECTED:
                discrepancies.append(
                    ReconciliationDiscrepancy(
                        order_id=order.order_id,
                        reason="broker_rejected",
                        expected=str(order.quantity),
                        actual=fill.reason or "rejected",
                    )
                )
                continue
            if fill.filled_quantity != order.quantity:
                discrepancies.append(
                    ReconciliationDiscrepancy(
                        order_id=order.order_id,
                        reason="quantity_mismatch",
                        expected=str(order.quantity),
                        actual=str(fill.filled_quantity),
                    )
                )
                continue
            matched += 1
        return ReconciliationReport(matched=matched, discrepancies=tuple(discrepancies))
