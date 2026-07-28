from __future__ import annotations

from enum import StrEnum


class PositionDirection(StrEnum):
    LONG = "long"
    SHORT = "short"


class PositionStatus(StrEnum):
    OPEN = "OPEN"
    MONITORING = "MONITORING"
    REDUCING = "REDUCING"
    EXITING = "EXITING"
    CLOSED = "CLOSED"


class MeetingStatus(StrEnum):
    CREATED = "created"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class MessageType(StrEnum):
    DISCUSSION = "discussion"
    TOOL = "tool"
    SYSTEM = "system"


class AgentRole(StrEnum):
    RESEARCH_LEAD = "Research Lead"
    EVALUATION_LEAD = "Evaluation Lead"
    RISK_OFFICER = "Risk Officer"
    PORTFOLIO_MANAGER = "Portfolio Manager"
    CHAIRMAN = "Chairman Agent"


class DocumentLifecycleState(StrEnum):
    DISCOVERED = "DISCOVERED"
    INGESTED = "INGESTED"
    PROCESSED = "PROCESSED"
    FACT_EXTRACTED = "FACT_EXTRACTED"
    LINKED = "LINKED"
    ARCHIVED = "ARCHIVED"


class FactCategory(StrEnum):
    FINANCIAL = "financial"
    MANAGEMENT = "management"
    PRODUCT = "product"
    REGULATORY = "regulatory"
    MACRO = "macro"
    MARKET = "market"
    RISK = "risk"


class IdeaStatus(StrEnum):
    DISCOVERED = "DISCOVERED"
    SCREENING = "SCREENING"
    PROMOTED = "PROMOTED"
    REJECTED = "REJECTED"


class MemoryCategory(StrEnum):
    OBSERVATION = "observation"
    LESSON = "lesson"
    MISTAKE = "mistake"
    SUCCESS = "success"
    WARNING = "warning"
    POLICY = "policy"
    ASSUMPTION = "assumption"
    PATTERN = "pattern"


class MemoryScope(StrEnum):
    WORKING = "working"
    AGENT = "agent"
    FIRM = "firm"


class ToolRiskLevel(StrEnum):
    READ_ONLY = "0"
    RESEARCH = "1"
    ANALYSIS = "2"
    PORTFOLIO = "3"
    TRADING = "4"