from __future__ import annotations

from sqlalchemy import create_engine, inspect

from fintra_backend.db.base import Base
from fintra_backend.db.models import (  # noqa: F401
    AgentModel,
    BrokerAccountModel,
    ConstitutionModel,
    EventModel,
    ExecutionModel,
    MeetingDecisionModel,
    MeetingMessageModel,
    MeetingModel,
    MeetingParticipantModel,
    MeetingVoteModel,
    OrderModel,
    PortfolioModel,
    PositionModel,
    SecurityModel,
    ThesisModel,
)


def test_metadata_contains_first_slice_tables() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    table_names = set(inspect(engine).get_table_names())

    assert {
        "constitutions",
        "portfolios",
        "securities",
        "agents",
        "broker_accounts",
        "theses",
        "meetings",
        "meeting_participants",
        "meeting_messages",
        "meeting_votes",
        "meeting_decisions",
        "positions",
        "orders",
        "executions",
        "events",
    }.issubset(table_names)