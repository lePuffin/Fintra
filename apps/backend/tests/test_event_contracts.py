from __future__ import annotations

from fintra_backend.contracts.events import (
    API_TO_WEBSOCKET_TOPIC,
    DOMAIN_TO_API_EVENT,
    ApiEventName,
    DomainEventName,
    WebSocketTopic,
)


def test_domain_to_api_event_mapping_matches_documented_examples() -> None:
    assert DOMAIN_TO_API_EVENT[DomainEventName.MEETING_STARTED] is ApiEventName.MEETING_STARTED
    assert (
        DOMAIN_TO_API_EVENT[DomainEventName.MEETING_DECISION_CREATED]
        is ApiEventName.DECISION_CREATED
    )
    assert DOMAIN_TO_API_EVENT[DomainEventName.AGENT_VOTE_CAST] is ApiEventName.VOTE_UPDATED


def test_api_to_websocket_mapping_matches_documented_examples() -> None:
    assert API_TO_WEBSOCKET_TOPIC[ApiEventName.MEETING_STARTED] is WebSocketTopic.MEETING_MESSAGE
    assert API_TO_WEBSOCKET_TOPIC[ApiEventName.DECISION_CREATED] is WebSocketTopic.MEETING_COMPLETE
    assert API_TO_WEBSOCKET_TOPIC[ApiEventName.VOTE_UPDATED] is WebSocketTopic.VOTE_UPDATE