from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from fintra_backend.contracts.events import (
    API_TO_WEBSOCKET_TOPIC,
    DOMAIN_TO_API_EVENT,
    ApiEventName,
    DomainEventName,
    WebSocketTopic,
)
from fintra_backend.db.models import EventModel
from fintra_backend.db.repositories import EventRepository


@dataclass(slots=True)
class PublishedEvent:
    event_id: UUID
    domain_event_name: DomainEventName
    api_event_name: ApiEventName
    websocket_topic: WebSocketTopic
    aggregate_type: str
    aggregate_id: UUID
    payload: dict[str, object]


def map_domain_event_to_api_event(domain_event_name: DomainEventName) -> ApiEventName:
    return DOMAIN_TO_API_EVENT[domain_event_name]


def map_api_event_to_websocket_topic(api_event_name: ApiEventName) -> WebSocketTopic:
    return API_TO_WEBSOCKET_TOPIC[api_event_name]


def build_portfolio_event_payload(
    *,
    thesis_id: UUID,
    portfolio_id: UUID,
    position_id: UUID,
    decision_type: str,
    trade_action: str | None,
    resulting_thesis_status: str,
    quantity: Decimal | None,
    price: Decimal | None,
    correlation_id: UUID,
    causation_id: UUID,
    trace_id: UUID,
) -> dict[str, object]:
    return {
        "event_id": str(uuid4()),
        "thesis_id": str(thesis_id),
        "portfolio_id": str(portfolio_id),
        "position_id": str(position_id),
        "decision_type": decision_type,
        "trade_action": trade_action,
        "resulting_thesis_status": resulting_thesis_status,
        "quantity": str(quantity) if quantity is not None else None,
        "price": str(price) if price is not None else None,
        "occurred_at": datetime.now(UTC).isoformat(),
        "correlation_id": str(correlation_id),
        "causation_id": str(causation_id),
        "trace_id": str(trace_id),
    }


def build_trade_event_payload(
    *,
    order_id: UUID,
    thesis_id: UUID,
    portfolio_id: UUID,
    decision_type: str,
    trade_action: str | None,
    resulting_thesis_status: str,
    quantity: Decimal | None,
    price: Decimal | None,
    execution_status: str,
    correlation_id: UUID,
    causation_id: UUID,
    trace_id: UUID,
) -> dict[str, object]:
    return {
        "event_id": str(uuid4()),
        "order_id": str(order_id),
        "thesis_id": str(thesis_id),
        "portfolio_id": str(portfolio_id),
        "decision_type": decision_type,
        "trade_action": trade_action,
        "resulting_thesis_status": resulting_thesis_status,
        "quantity": str(quantity) if quantity is not None else None,
        "price": str(price) if price is not None else None,
        "execution_status": execution_status,
        "occurred_at": datetime.now(UTC).isoformat(),
        "correlation_id": str(correlation_id),
        "causation_id": str(causation_id),
        "trace_id": str(trace_id),
    }


def build_broker_event_payload(
    *,
    broker_order_id: UUID,
    order_id: UUID | None,
    thesis_id: UUID | None,
    portfolio_id: UUID | None,
    decision_type: str | None,
    trade_action: str | None,
    resulting_thesis_status: str | None,
    broker_status: str,
    correlation_id: UUID,
    causation_id: UUID,
    trace_id: UUID,
) -> dict[str, object]:
    return {
        "event_id": str(uuid4()),
        "broker_order_id": str(broker_order_id),
        "order_id": str(order_id) if order_id is not None else None,
        "thesis_id": str(thesis_id) if thesis_id is not None else None,
        "portfolio_id": str(portfolio_id) if portfolio_id is not None else None,
        "decision_type": decision_type,
        "trade_action": trade_action,
        "resulting_thesis_status": resulting_thesis_status,
        "broker_status": broker_status,
        "occurred_at": datetime.now(UTC).isoformat(),
        "correlation_id": str(correlation_id),
        "causation_id": str(causation_id),
        "trace_id": str(trace_id),
    }


@dataclass(slots=True)
class EventPublisher:
    event_repository: EventRepository

    def publish(
        self,
        *,
        domain_event_name: DomainEventName,
        aggregate_type: str,
        aggregate_id: UUID,
        payload: dict[str, object],
    ) -> PublishedEvent:
        api_event_name = map_domain_event_to_api_event(domain_event_name)
        websocket_topic = map_api_event_to_websocket_topic(api_event_name)

        persisted = self.event_repository.append(
            EventModel(
                id=uuid4(),
                event_type=domain_event_name.value,
                aggregate_type=aggregate_type,
                aggregate_id=aggregate_id,
                payload_jsonb=payload,
            )
        )

        return PublishedEvent(
            event_id=persisted.id,
            domain_event_name=domain_event_name,
            api_event_name=api_event_name,
            websocket_topic=websocket_topic,
            aggregate_type=aggregate_type,
            aggregate_id=aggregate_id,
            payload=payload,
        )