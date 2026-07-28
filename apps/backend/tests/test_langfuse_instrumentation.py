from __future__ import annotations

import logging

import pytest

from fintra_backend.foundation.settings import Settings
from fintra_backend.foundation.telemetry import create_langfuse_exporter


def test_langfuse_exporter_not_created_when_disabled() -> None:
    exporter = create_langfuse_exporter(Settings(langfuse_enabled=False))
    assert exporter is None


def test_langfuse_exporter_emits_structured_runtime_event(caplog: pytest.LogCaptureFixture) -> None:
    settings = Settings(
        langfuse_enabled=True,
        langfuse_host="https://langfuse.internal",
        langfuse_public_key="pk-test",
        langfuse_secret_key="sk-test",
    )
    exporter = create_langfuse_exporter(settings)
    assert exporter is not None

    with caplog.at_level(logging.INFO, logger="fintra.langfuse"):
        exporter.record_runtime_event(
            name="agent.cost",
            payload={"meeting_id": "m-1", "cost": "0.01"},
        )

    messages = [record.message for record in caplog.records]
    assert any("langfuse_event=" in message for message in messages)
    assert any("agent.cost" in message for message in messages)
