from __future__ import annotations

import uuid
from decimal import Decimal

from fintra_backend.contracts.events import ApiEventName, DomainEventName, WebSocketTopic
from fintra_backend.db.base import Base
from fintra_backend.db.repositories import EventRepository
from fintra_backend.db.session import create_engine, create_session_factory
from fintra_backend.domain.eventing import (
    EventPublisher,
    build_broker_event_payload,
    build_portfolio_event_payload,
    build_trade_event_payload,
    map_api_event_to_websocket_topic,
    map_domain_event_to_api_event,
)


def test_event_publisher_persists_and_maps_events_across_layers() -> None:
    session_factory = create_session_factory("sqlite:///:memory:")
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory.configure(bind=engine)

    publisher = EventPublisher(EventRepository(session_factory))
    aggregate_id = uuid.uuid4()
    payload = {"decision_type": "BUY"}

    published = publisher.publish(
        domain_event_name=DomainEventName.MEETING_DECISION_CREATED,
        aggregate_type="meeting",
        aggregate_id=aggregate_id,
        payload=payload,
    )

    assert published.domain_event_name is DomainEventName.MEETING_DECISION_CREATED
    assert published.api_event_name is ApiEventName.DECISION_CREATED
    assert published.websocket_topic is WebSocketTopic.MEETING_COMPLETE
    assert published.aggregate_id == aggregate_id


def test_mapping_helpers_match_documented_event_layers() -> None:
    assert map_domain_event_to_api_event(DomainEventName.MEETING_STARTED) is ApiEventName.MEETING_STARTED
    assert map_api_event_to_websocket_topic(ApiEventName.VOTE_UPDATED) is WebSocketTopic.VOTE_UPDATE


def test_payload_builders_cover_monitoring_and_rejection_cases() -> None:
    correlation_id = uuid.uuid4()
    causation_id = uuid.uuid4()
    trace_id = uuid.uuid4()

    portfolio_payload = build_portfolio_event_payload(
        thesis_id=uuid.uuid4(),
        portfolio_id=uuid.uuid4(),
        position_id=uuid.uuid4(),
        decision_type="HOLD",
        trade_action=None,
        resulting_thesis_status="ACTIVE",
        quantity=None,
        price=None,
        correlation_id=correlation_id,
        causation_id=causation_id,
        trace_id=trace_id,
    )
    assert portfolio_payload["trade_action"] is None
    assert portfolio_payload["resulting_thesis_status"] == "ACTIVE"

    trade_payload = build_trade_event_payload(
        order_id=uuid.uuid4(),
        thesis_id=uuid.uuid4(),
        portfolio_id=uuid.uuid4(),
        decision_type="BUY",
        trade_action="BUY",
        resulting_thesis_status="UNDER_REVIEW",
        quantity=Decimal("10"),
        price=Decimal("101.25"),
        execution_status="rejected",
        correlation_id=correlation_id,
        causation_id=causation_id,
        trace_id=trace_id,
    )
    assert trade_payload["decision_type"] == "BUY"
    assert trade_payload["trade_action"] == "BUY"
    assert trade_payload["resulting_thesis_status"] == "UNDER_REVIEW"

    broker_payload = build_broker_event_payload(
        broker_order_id=uuid.uuid4(),
        order_id=uuid.uuid4(),
        thesis_id=uuid.uuid4(),
        portfolio_id=uuid.uuid4(),
        decision_type="SELL",
        trade_action="SELL",
        resulting_thesis_status="ACTIVE",
        broker_status="acknowledged",
        correlation_id=correlation_id,
        causation_id=causation_id,
        trace_id=trace_id,
    )
    assert broker_payload["broker_status"] == "acknowledged"
    assert broker_payload["trade_action"] == "SELL"