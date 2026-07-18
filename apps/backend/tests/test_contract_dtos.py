from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

from fintra_backend.contracts.dtos import BrokerEventDTO, DecisionDTO, PortfolioEventDTO
from fintra_backend.contracts.enums import DecisionType, ThesisStatus, TradeAction
from fintra_backend.contracts.events import ApiEventName


def test_decision_dto_carries_required_first_slice_fields() -> None:
    dto = DecisionDTO(
        meeting_id=uuid4(),
        decision_type=DecisionType.BUY,
        confidence=81,
        position_size=Decimal("0.1250"),
        rationale="High conviction long thesis.",
        trade_action=TradeAction.BUY,
        resulting_thesis_status=ThesisStatus.ACTIVE,
    )

    assert dto.model_dump(mode="json") == {
        "meeting_id": str(dto.meeting_id),
        "decision_type": "BUY",
        "confidence": 81,
        "position_size": "0.1250",
        "rationale": "High conviction long thesis.",
        "trade_action": "BUY",
        "resulting_thesis_status": "ACTIVE",
    }


def test_portfolio_event_dto_supports_monitoring_without_trade_action() -> None:
    dto = PortfolioEventDTO(
        event_id=uuid4(),
        event_type=ApiEventName.POSITION_MONITORED,
        thesis_id=uuid4(),
        portfolio_id=uuid4(),
        position_id=uuid4(),
        decision_type=DecisionType.HOLD,
        trade_action=None,
        resulting_thesis_status=ThesisStatus.ACTIVE,
        quantity=None,
        price=None,
        timestamp=datetime.now(UTC),
    )

    assert dto.trade_action is None
    assert dto.decision_type is DecisionType.HOLD


def test_broker_event_dto_supports_execution_fields() -> None:
    dto = BrokerEventDTO(
        event_id=uuid4(),
        event_type=ApiEventName.ORDER_FILLED,
        order_id=uuid4(),
        thesis_id=uuid4(),
        portfolio_id=uuid4(),
        broker_account_id=uuid4(),
        decision_type=DecisionType.COVER,
        trade_action=TradeAction.COVER,
        resulting_thesis_status=ThesisStatus.CLOSED,
        quantity=Decimal("10"),
        price=Decimal("101.25"),
        broker_status="filled",
        timestamp=datetime.now(UTC),
    )

    assert dto.event_type is ApiEventName.ORDER_FILLED
    assert dto.resulting_thesis_status is ThesisStatus.CLOSED