from __future__ import annotations

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect


def test_alembic_upgrade_applies_bootstrap_revision(tmp_path: Path) -> None:
    database_path = tmp_path / "bootstrap.db"
    config = Config("alembic.ini")
    config.set_main_option("script_location", "migrations")
    config.set_main_option("sqlalchemy.url", f"sqlite:///{database_path}")

    command.upgrade(config, "head")

    inspector = inspect(create_engine(f"sqlite:///{database_path}"))
    table_names = set(inspector.get_table_names())

    assert "alembic_version" in table_names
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


def test_alembic_upgrade_applies_reporting_observability_revision(tmp_path: Path) -> None:
    database_path = tmp_path / "reporting.db"
    config = Config("alembic.ini")
    config.set_main_option("script_location", "migrations")
    config.set_main_option("sqlalchemy.url", f"sqlite:///{database_path}")

    command.upgrade(config, "head")

    inspector = inspect(create_engine(f"sqlite:///{database_path}"))
    table_names = set(inspector.get_table_names())

    assert {
        "reports",
        "report_versions",
        "tool_traces",
        "agent_costs",
        "meeting_costs",
    }.issubset(table_names)