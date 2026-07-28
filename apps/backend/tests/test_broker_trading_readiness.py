from __future__ import annotations

from decimal import Decimal
from uuid import UUID, uuid4

import pytest

from fintra_backend.domain.broker import (
    BrokerConnectionError,
    BrokerFill,
    BrokerMode,
    InternalOrderView,
    KillSwitch,
    KillSwitchEngagedError,
    LiveBrokerAdapter,
    OrderRequest,
    OrderState,
    PaperBrokerAdapter,
    ReconciliationService,
    TradingEnablementError,
    TradingEnablementGate,
)


def test_paper_broker_fills_orders_at_reference_price() -> None:
    security_id = uuid4()
    broker = PaperBrokerAdapter()
    broker.set_reference_price(security_id, Decimal("42.50"))

    fill = broker.place_order(
        OrderRequest(security_id=security_id, action="buy", quantity=Decimal("10"))
    )

    assert fill.state is OrderState.FILLED
    assert fill.filled_quantity == Decimal("10")
    assert fill.price == Decimal("42.50")
    assert broker.get_fill(fill.broker_order_id) == fill


def test_paper_broker_rejects_flagged_security() -> None:
    security_id = uuid4()
    broker = PaperBrokerAdapter(reject_securities={security_id})

    fill = broker.place_order(
        OrderRequest(security_id=security_id, action="buy", quantity=Decimal("5"))
    )

    assert fill.state is OrderState.REJECTED
    assert fill.reason == "rejected_by_broker"


def test_reconciliation_reports_clean_when_fills_match() -> None:
    security_id = uuid4()
    broker = PaperBrokerAdapter()
    broker.set_reference_price(security_id, Decimal("10"))
    fill = broker.place_order(
        OrderRequest(security_id=security_id, action="buy", quantity=Decimal("3"))
    )
    internal = InternalOrderView(
        order_id=fill.broker_order_id, security_id=security_id, quantity=Decimal("3")
    )

    report = ReconciliationService().reconcile(
        internal_orders=[internal],
        broker_fills={fill.broker_order_id: fill},
    )

    assert report.is_clean
    assert report.matched == 1


def test_reconciliation_flags_missing_and_rejected_and_mismatched() -> None:
    security_id = uuid4()
    broker = PaperBrokerAdapter(reject_securities={security_id})
    rejected_fill = broker.place_order(
        OrderRequest(security_id=security_id, action="buy", quantity=Decimal("4"))
    )

    missing_order = InternalOrderView(
        order_id=uuid4(), security_id=uuid4(), quantity=Decimal("2")
    )
    rejected_order = InternalOrderView(
        order_id=rejected_fill.broker_order_id,
        security_id=security_id,
        quantity=Decimal("4"),
    )

    report = ReconciliationService().reconcile(
        internal_orders=[missing_order, rejected_order],
        broker_fills={rejected_fill.broker_order_id: rejected_fill},
    )

    reasons = {d.reason for d in report.discrepancies}
    assert reasons == {"missing_broker_fill", "broker_rejected"}
    assert report.matched == 0
    assert not report.is_clean


def test_enablement_gate_blocks_live_when_disabled() -> None:
    gate = TradingEnablementGate(live_trading_enabled=False)

    # Paper mode is always allowed.
    gate.ensure_can_trade(BrokerMode.PAPER)

    with pytest.raises(TradingEnablementError):
        gate.ensure_can_trade(BrokerMode.LIVE)


def test_enablement_gate_allows_live_when_enabled() -> None:
    gate = TradingEnablementGate(live_trading_enabled=True)

    gate.ensure_can_trade(BrokerMode.LIVE)


def test_kill_switch_halts_all_trading_and_recovers() -> None:
    kill_switch = KillSwitch()
    gate = TradingEnablementGate(live_trading_enabled=True, kill_switch=kill_switch)

    gate.ensure_can_trade(BrokerMode.LIVE)

    kill_switch.engage("broker connectivity lost")
    with pytest.raises(KillSwitchEngagedError):
        gate.ensure_can_trade(BrokerMode.PAPER)
    with pytest.raises(KillSwitchEngagedError):
        gate.ensure_can_trade(BrokerMode.LIVE)

    kill_switch.reset()
    gate.ensure_can_trade(BrokerMode.LIVE)


class _StubBrokerClient:
    def __init__(self) -> None:
        self.submitted: list[OrderRequest] = []

    def submit(self, request: OrderRequest) -> BrokerFill:
        self.submitted.append(request)
        order_id = uuid4()
        return BrokerFill(
            broker_order_id=order_id,
            security_id=request.security_id,
            state=OrderState.FILLED,
            filled_quantity=request.quantity,
            price=request.limit_price or Decimal("100"),
        )

    def fetch(self, broker_order_id: UUID) -> BrokerFill | None:
        return None


def test_live_broker_adapter_delegates_to_client_when_connected() -> None:
    client = _StubBrokerClient()
    adapter = LiveBrokerAdapter(client=client)

    assert adapter.mode is BrokerMode.LIVE
    fill = adapter.place_order(
        OrderRequest(security_id=uuid4(), action="buy", quantity=Decimal("7"))
    )

    assert fill.state is OrderState.FILLED
    assert fill.filled_quantity == Decimal("7")
    assert len(client.submitted) == 1


def test_live_broker_adapter_refuses_to_trade_while_disconnected() -> None:
    adapter = LiveBrokerAdapter(client=_StubBrokerClient())
    adapter.mark_disconnected("broker connectivity lost")

    with pytest.raises(BrokerConnectionError):
        adapter.place_order(
            OrderRequest(security_id=uuid4(), action="buy", quantity=Decimal("1"))
        )

    adapter.mark_connected()
    fill = adapter.place_order(
        OrderRequest(security_id=uuid4(), action="buy", quantity=Decimal("1"))
    )
    assert fill.state is OrderState.FILLED

