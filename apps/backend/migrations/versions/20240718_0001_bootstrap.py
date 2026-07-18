"""create initial vertical slice schema

Revision ID: 20240718_0001
Revises:
Create Date: 2024-07-18 00:00:00
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op


revision = "20240718_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    uuid_type = sa.String(length=36)
    thesis_status = sa.Enum(
        "DISCOVERED",
        "RESEARCHING",
        "UNDER_REVIEW",
        "APPROVED",
        "REJECTED",
        "HOLD",
        "ACTIVE",
        "CLOSED",
        "ARCHIVED",
        name="thesisstatus",
        native_enum=False,
    )
    vote_type = sa.Enum(
        "strong_buy",
        "buy",
        "hold",
        "sell",
        "strong_sell",
        name="votetype",
        native_enum=False,
    )
    decision_type = sa.Enum(
        "BUY",
        "SELL",
        "SHORT",
        "COVER",
        "HOLD",
        "DROP",
        name="decisiontype",
        native_enum=False,
    )
    trade_action = sa.Enum(
        "BUY",
        "SELL",
        "SHORT",
        "COVER",
        name="tradeaction",
        native_enum=False,
    )
    meeting_status = sa.Enum(
        "created",
        "in_progress",
        "completed",
        "cancelled",
        name="meetingstatus",
        native_enum=False,
    )
    message_type = sa.Enum(
        "discussion",
        "tool",
        "system",
        name="messagetype",
        native_enum=False,
    )
    position_direction = sa.Enum("long", "short", name="positiondirection", native_enum=False)
    position_status = sa.Enum(
        "OPEN",
        "MONITORING",
        "REDUCING",
        "EXITING",
        "CLOSED",
        name="positionstatus",
        native_enum=False,
    )

    op.create_table(
        "constitutions",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("version", sa.String(length=50), nullable=False),
        sa.Column("markdown_content", sa.Text(), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
    )
    op.create_table(
        "portfolios",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False),
    )
    op.create_table(
        "securities",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("ticker", sa.String(length=32), nullable=False, unique=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("exchange", sa.String(length=64), nullable=True),
        sa.Column("currency", sa.String(length=16), nullable=True),
        sa.Column("sector", sa.String(length=128), nullable=True),
        sa.Column("industry", sa.String(length=128), nullable=True),
        sa.Column("asset_type", sa.String(length=32), nullable=True),
    )
    op.create_table(
        "agents",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False),
    )
    op.create_table(
        "broker_accounts",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("portfolio_id", uuid_type, sa.ForeignKey("portfolios.id"), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
    )
    op.create_table(
        "theses",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("portfolio_id", uuid_type, sa.ForeignKey("portfolios.id"), nullable=False),
        sa.Column("status", thesis_status, nullable=False),
        sa.Column("current_version", sa.Integer(), nullable=False),
    )
    op.create_table(
        "meetings",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("constitution_id", uuid_type, sa.ForeignKey("constitutions.id"), nullable=False),
        sa.Column("portfolio_id", uuid_type, sa.ForeignKey("portfolios.id"), nullable=False),
        sa.Column("meeting_type", sa.String(length=64), nullable=False),
        sa.Column("trigger_type", sa.String(length=64), nullable=False),
        sa.Column("status", meeting_status, nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_table(
        "meeting_participants",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("meeting_id", uuid_type, sa.ForeignKey("meetings.id"), nullable=False),
        sa.Column("agent_id", uuid_type, sa.ForeignKey("agents.id"), nullable=False),
    )
    op.create_table(
        "meeting_messages",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("meeting_id", uuid_type, sa.ForeignKey("meetings.id"), nullable=False),
        sa.Column("agent_id", uuid_type, sa.ForeignKey("agents.id"), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("message_type", message_type, nullable=False),
    )
    op.create_table(
        "meeting_votes",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("meeting_id", uuid_type, sa.ForeignKey("meetings.id"), nullable=False),
        sa.Column("agent_id", uuid_type, sa.ForeignKey("agents.id"), nullable=False),
        sa.Column("vote", vote_type, nullable=False),
        sa.Column("confidence", sa.Integer(), nullable=False),
    )
    op.create_table(
        "meeting_decisions",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("meeting_id", uuid_type, sa.ForeignKey("meetings.id"), nullable=False),
        sa.Column("action", decision_type, nullable=False),
        sa.Column("confidence", sa.Integer(), nullable=False),
        sa.Column("position_size", sa.Numeric(10, 4), nullable=True),
        sa.Column("rationale", sa.Text(), nullable=False),
    )
    op.create_table(
        "positions",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("portfolio_id", uuid_type, sa.ForeignKey("portfolios.id"), nullable=False),
        sa.Column("thesis_id", uuid_type, sa.ForeignKey("theses.id"), nullable=False),
        sa.Column("security_id", uuid_type, sa.ForeignKey("securities.id"), nullable=False),
        sa.Column("direction", position_direction, nullable=False),
        sa.Column("status", position_status, nullable=False),
    )
    op.create_table(
        "orders",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("broker_account_id", uuid_type, sa.ForeignKey("broker_accounts.id"), nullable=False),
        sa.Column("position_id", uuid_type, sa.ForeignKey("positions.id"), nullable=False),
        sa.Column("action", trade_action, nullable=False),
        sa.Column("quantity", sa.Numeric(18, 6), nullable=False),
        sa.Column("order_type", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
    )
    op.create_table(
        "executions",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("order_id", uuid_type, sa.ForeignKey("orders.id"), nullable=False),
        sa.Column("quantity", sa.Numeric(18, 6), nullable=False),
        sa.Column("execution_price", sa.Numeric(18, 6), nullable=False),
        sa.Column("executed_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "events",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("event_type", sa.String(length=255), nullable=False),
        sa.Column("aggregate_type", sa.String(length=255), nullable=False),
        sa.Column("aggregate_id", uuid_type, nullable=False),
        sa.Column("payload_jsonb", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("events")
    op.drop_table("executions")
    op.drop_table("orders")
    op.drop_table("positions")
    op.drop_table("meeting_decisions")
    op.drop_table("meeting_votes")
    op.drop_table("meeting_messages")
    op.drop_table("meeting_participants")
    op.drop_table("meetings")
    op.drop_table("theses")
    op.drop_table("broker_accounts")
    op.drop_table("agents")
    op.drop_table("securities")
    op.drop_table("portfolios")
    op.drop_table("constitutions")


def downgrade() -> None:
    pass