from __future__ import annotations

import json

from fintra_backend.contracts.enums import DecisionType, ThesisStatus, TradeAction, VoteType


def test_enum_values_match_contract() -> None:
    assert [status.value for status in ThesisStatus] == [
        "DISCOVERED",
        "RESEARCHING",
        "UNDER_REVIEW",
        "APPROVED",
        "REJECTED",
        "HOLD",
        "ACTIVE",
        "CLOSED",
        "ARCHIVED",
    ]
    assert [decision.value for decision in DecisionType] == [
        "BUY",
        "SELL",
        "SHORT",
        "COVER",
        "HOLD",
        "DROP",
    ]
    assert [action.value for action in TradeAction] == ["BUY", "SELL", "SHORT", "COVER"]
    assert [vote.value for vote in VoteType] == [
        "strong_buy",
        "buy",
        "hold",
        "sell",
        "strong_sell",
    ]


def test_enum_serialization_is_deterministic() -> None:
    payload = {
        "thesis_status": ThesisStatus.ACTIVE,
        "decision_type": DecisionType.BUY,
        "trade_action": TradeAction.BUY,
        "vote_type": VoteType.STRONG_BUY,
    }

    serialized = json.dumps(payload)

    assert serialized == (
        '{"thesis_status": "ACTIVE", "decision_type": "BUY", '
        '"trade_action": "BUY", "vote_type": "strong_buy"}'
    )


def test_enum_deserialization_round_trips() -> None:
    assert ThesisStatus("ARCHIVED") is ThesisStatus.ARCHIVED
    assert DecisionType("SHORT") is DecisionType.SHORT
    assert TradeAction("COVER") is TradeAction.COVER
    assert VoteType("strong_sell") is VoteType.STRONG_SELL