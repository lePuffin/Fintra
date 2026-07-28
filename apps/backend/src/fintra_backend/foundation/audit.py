"""Audit logging for privileged operations.

Emits immutable, structured audit records for sensitive actions (enabling live
trading, engaging the kill switch, etc.). Records are written to a dedicated
logger so they can be shipped to a tamper-evident sink in production, and are
also retained in a bounded in-memory ring for inspection and tests.
"""

from __future__ import annotations

import json
import logging
from collections import deque
from dataclasses import dataclass
from datetime import UTC, datetime

_AUDIT_LOGGER_NAME = "fintra.audit"


@dataclass(slots=True, frozen=True)
class AuditRecord:
    timestamp: str
    actor: str
    action: str
    outcome: str
    detail: str | None = None

    def to_dict(self) -> dict[str, str | None]:
        return {
            "timestamp": self.timestamp,
            "actor": self.actor,
            "action": self.action,
            "outcome": self.outcome,
            "detail": self.detail,
        }


class AuditLogger:
    """Append-only audit trail for privileged actions."""

    def __init__(self, *, capacity: int = 1000) -> None:
        self._logger = logging.getLogger(_AUDIT_LOGGER_NAME)
        self._records: deque[AuditRecord] = deque(maxlen=capacity)

    def record(
        self,
        *,
        actor: str,
        action: str,
        outcome: str,
        detail: str | None = None,
    ) -> AuditRecord:
        entry = AuditRecord(
            timestamp=datetime.now(UTC).isoformat(),
            actor=actor,
            action=action,
            outcome=outcome,
            detail=detail,
        )
        self._records.append(entry)
        self._logger.info(json.dumps({"audit": entry.to_dict()}))
        return entry

    def recent(self, limit: int = 100) -> list[AuditRecord]:
        if limit <= 0:
            return []
        return list(self._records)[-limit:]
