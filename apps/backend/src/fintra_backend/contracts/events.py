from __future__ import annotations

from enum import StrEnum

# Frozen contract surface version for the first production-facing release candidate.
# Bump only with an intentional, reviewed contract change.
CONTRACTS_VERSION = "1.0.0-rc1"


class DomainEventName(StrEnum):
    MEETING_STARTED = "meeting.started"
    MEETING_ENDED = "meeting.ended"
    MEETING_DECISION_CREATED = "meeting.decision_created"
    AGENT_VOTE_CAST = "agent.vote_cast"
    CHAIRMAN_MEETING_STARTED = "chairman.meeting_started"
    CHAIRMAN_REQUESTED_VOTE = "chairman.requested_vote"
    CHAIRMAN_REQUESTED_RESEARCH = "chairman.requested_research"
    CHAIRMAN_REQUESTED_RISK_REVIEW = "chairman.requested_risk_review"
    THESIS_STATUS_CHANGED = "thesis.status_changed"
    PORTFOLIO_POSITION_OPENED = "portfolio.position_opened"
    PORTFOLIO_POSITION_INCREASED = "portfolio.position_increased"
    PORTFOLIO_POSITION_REDUCED = "portfolio.position_reduced"
    PORTFOLIO_POSITION_CLOSED = "portfolio.position_closed"
    PORTFOLIO_POSITION_MONITORED = "portfolio.position_monitored"
    PORTFOLIO_EXPOSURE_CHANGED = "portfolio.exposure_changed"
    TRADE_SUBMITTED = "trade.submitted"
    TRADE_EXECUTED = "trade.executed"
    TRADE_REJECTED = "trade.rejected"
    BROKER_CONNECTED = "broker.connected"
    BROKER_DISCONNECTED = "broker.disconnected"
    BROKER_ORDER_ACKNOWLEDGED = "broker.order_acknowledged"
    BROKER_ORDER_REJECTED = "broker.order_rejected"
    RESEARCH_DOCUMENT_INGESTED = "research.document_ingested"
    RESEARCH_FACT_EXTRACTED = "research.fact_extracted"
    RESEARCH_LEAD_CREATED = "research.lead_created"
    MEMORY_RECORDED = "memory.recorded"
    TOOL_INVOKED = "tool.invoked"


class ApiEventName(StrEnum):
    MEETING_STARTED = "MeetingStarted"
    MEETING_ENDED = "MeetingEnded"
    AGENT_SPOKE = "AgentSpoke"
    AGENT_INTERRUPTED = "AgentInterrupted"
    VOTE_UPDATED = "VoteUpdated"
    DECISION_CREATED = "DecisionCreated"
    TOOL_STARTED = "ToolStarted"
    TOOL_COMPLETED = "ToolCompleted"
    CHAIRMAN_MEETING_STARTED = "ChairmanMeetingStarted"
    CHAIRMAN_REQUESTED_VOTE = "ChairmanRequestedVote"
    CHAIRMAN_REQUESTED_RESEARCH = "ChairmanRequestedResearch"
    CHAIRMAN_REQUESTED_RISK_REVIEW = "ChairmanRequestedRiskReview"
    POSITION_OPENED = "PositionOpened"
    POSITION_INCREASED = "PositionIncreased"
    POSITION_REDUCED = "PositionReduced"
    POSITION_CLOSED = "PositionClosed"
    POSITION_MONITORED = "PositionMonitored"
    EXPOSURE_CHANGED = "ExposureChanged"
    BROKER_CONNECTED = "BrokerConnected"
    BROKER_DISCONNECTED = "BrokerDisconnected"
    ORDER_SUBMITTED = "OrderSubmitted"
    ORDER_FILLED = "OrderFilled"
    ORDER_REJECTED = "OrderRejected"
    DIVIDEND_RECEIVED = "DividendReceived"
    SPLIT_PROCESSED = "SplitProcessed"
    CASH_MOVEMENT = "CashMovement"
    RESEARCH_INGESTED = "ResearchIngested"
    FACT_EXTRACTED = "FactExtracted"
    LEAD_CREATED = "LeadCreated"
    MEMORY_RECORDED = "MemoryRecorded"
    TOOL_INVOKED = "ToolInvoked"


class WebSocketTopic(StrEnum):
    MEETING_MESSAGE = "ws.meeting_message"
    VOTE_UPDATE = "ws.vote_update"
    AGENT_STATUS = "ws.agent_status"
    TOOL_ACTIVITY = "ws.tool_activity"
    COST_UPDATE = "ws.cost_update"
    MEETING_COMPLETE = "ws.meeting_complete"
    RESEARCH_ACTIVITY = "ws.research_activity"


DOMAIN_TO_API_EVENT: dict[DomainEventName, ApiEventName] = {
    DomainEventName.MEETING_STARTED: ApiEventName.MEETING_STARTED,
    DomainEventName.MEETING_ENDED: ApiEventName.MEETING_ENDED,
    DomainEventName.MEETING_DECISION_CREATED: ApiEventName.DECISION_CREATED,
    DomainEventName.AGENT_VOTE_CAST: ApiEventName.VOTE_UPDATED,
    DomainEventName.CHAIRMAN_MEETING_STARTED: ApiEventName.CHAIRMAN_MEETING_STARTED,
    DomainEventName.CHAIRMAN_REQUESTED_VOTE: ApiEventName.CHAIRMAN_REQUESTED_VOTE,
    DomainEventName.CHAIRMAN_REQUESTED_RESEARCH: ApiEventName.CHAIRMAN_REQUESTED_RESEARCH,
    DomainEventName.CHAIRMAN_REQUESTED_RISK_REVIEW: ApiEventName.CHAIRMAN_REQUESTED_RISK_REVIEW,
    DomainEventName.PORTFOLIO_POSITION_OPENED: ApiEventName.POSITION_OPENED,
    DomainEventName.PORTFOLIO_POSITION_INCREASED: ApiEventName.POSITION_INCREASED,
    DomainEventName.PORTFOLIO_POSITION_REDUCED: ApiEventName.POSITION_REDUCED,
    DomainEventName.PORTFOLIO_POSITION_CLOSED: ApiEventName.POSITION_CLOSED,
    DomainEventName.PORTFOLIO_POSITION_MONITORED: ApiEventName.POSITION_MONITORED,
    DomainEventName.PORTFOLIO_EXPOSURE_CHANGED: ApiEventName.EXPOSURE_CHANGED,
    DomainEventName.TRADE_SUBMITTED: ApiEventName.ORDER_SUBMITTED,
    DomainEventName.TRADE_EXECUTED: ApiEventName.ORDER_FILLED,
    DomainEventName.TRADE_REJECTED: ApiEventName.ORDER_REJECTED,
    DomainEventName.BROKER_CONNECTED: ApiEventName.BROKER_CONNECTED,
    DomainEventName.BROKER_DISCONNECTED: ApiEventName.BROKER_DISCONNECTED,
    DomainEventName.BROKER_ORDER_ACKNOWLEDGED: ApiEventName.ORDER_SUBMITTED,
    DomainEventName.BROKER_ORDER_REJECTED: ApiEventName.ORDER_REJECTED,
    DomainEventName.RESEARCH_DOCUMENT_INGESTED: ApiEventName.RESEARCH_INGESTED,
    DomainEventName.RESEARCH_FACT_EXTRACTED: ApiEventName.FACT_EXTRACTED,
    DomainEventName.RESEARCH_LEAD_CREATED: ApiEventName.LEAD_CREATED,
    DomainEventName.MEMORY_RECORDED: ApiEventName.MEMORY_RECORDED,
    DomainEventName.TOOL_INVOKED: ApiEventName.TOOL_INVOKED,
}

API_TO_WEBSOCKET_TOPIC: dict[ApiEventName, WebSocketTopic] = {
    ApiEventName.MEETING_STARTED: WebSocketTopic.MEETING_MESSAGE,
    ApiEventName.MEETING_ENDED: WebSocketTopic.MEETING_COMPLETE,
    ApiEventName.AGENT_SPOKE: WebSocketTopic.MEETING_MESSAGE,
    ApiEventName.AGENT_INTERRUPTED: WebSocketTopic.MEETING_MESSAGE,
    ApiEventName.VOTE_UPDATED: WebSocketTopic.VOTE_UPDATE,
    ApiEventName.DECISION_CREATED: WebSocketTopic.MEETING_COMPLETE,
    ApiEventName.TOOL_STARTED: WebSocketTopic.TOOL_ACTIVITY,
    ApiEventName.TOOL_COMPLETED: WebSocketTopic.TOOL_ACTIVITY,
    ApiEventName.CHAIRMAN_MEETING_STARTED: WebSocketTopic.MEETING_MESSAGE,
    ApiEventName.CHAIRMAN_REQUESTED_VOTE: WebSocketTopic.MEETING_MESSAGE,
    ApiEventName.CHAIRMAN_REQUESTED_RESEARCH: WebSocketTopic.MEETING_MESSAGE,
    ApiEventName.CHAIRMAN_REQUESTED_RISK_REVIEW: WebSocketTopic.MEETING_MESSAGE,
    ApiEventName.POSITION_OPENED: WebSocketTopic.MEETING_COMPLETE,
    ApiEventName.POSITION_INCREASED: WebSocketTopic.MEETING_COMPLETE,
    ApiEventName.POSITION_REDUCED: WebSocketTopic.MEETING_COMPLETE,
    ApiEventName.POSITION_CLOSED: WebSocketTopic.MEETING_COMPLETE,
    ApiEventName.POSITION_MONITORED: WebSocketTopic.MEETING_COMPLETE,
    ApiEventName.EXPOSURE_CHANGED: WebSocketTopic.MEETING_COMPLETE,
    ApiEventName.ORDER_SUBMITTED: WebSocketTopic.MEETING_COMPLETE,
    ApiEventName.ORDER_FILLED: WebSocketTopic.MEETING_COMPLETE,
    ApiEventName.ORDER_REJECTED: WebSocketTopic.MEETING_COMPLETE,
    ApiEventName.BROKER_CONNECTED: WebSocketTopic.MEETING_COMPLETE,
    ApiEventName.BROKER_DISCONNECTED: WebSocketTopic.MEETING_COMPLETE,
    ApiEventName.DIVIDEND_RECEIVED: WebSocketTopic.MEETING_COMPLETE,
    ApiEventName.SPLIT_PROCESSED: WebSocketTopic.MEETING_COMPLETE,
    ApiEventName.CASH_MOVEMENT: WebSocketTopic.MEETING_COMPLETE,
    ApiEventName.RESEARCH_INGESTED: WebSocketTopic.RESEARCH_ACTIVITY,
    ApiEventName.FACT_EXTRACTED: WebSocketTopic.RESEARCH_ACTIVITY,
    ApiEventName.LEAD_CREATED: WebSocketTopic.RESEARCH_ACTIVITY,
    ApiEventName.MEMORY_RECORDED: WebSocketTopic.AGENT_STATUS,
    ApiEventName.TOOL_INVOKED: WebSocketTopic.TOOL_ACTIVITY,
}