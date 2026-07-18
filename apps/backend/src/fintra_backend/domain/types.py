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