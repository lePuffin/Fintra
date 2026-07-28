"""add reporting and observability tables

Revision ID: 20240719_0002
Revises: 20240718_0001
Create Date: 2024-07-19 00:00:00
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op


revision = "20240719_0002"
down_revision = "20240718_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    uuid_type = sa.String(length=36)

    op.create_table(
        "reports",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("meeting_id", uuid_type, sa.ForeignKey("meetings.id"), nullable=False),
        sa.Column("current_version", sa.Integer(), nullable=False),
    )
    op.create_table(
        "report_versions",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("report_id", uuid_type, sa.ForeignKey("reports.id"), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column("markdown_content", sa.Text(), nullable=False),
        sa.Column("json_content", sa.JSON(), nullable=False),
    )
    op.create_table(
        "tool_traces",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("meeting_id", uuid_type, sa.ForeignKey("meetings.id"), nullable=False),
        sa.Column("agent_id", uuid_type, sa.ForeignKey("agents.id"), nullable=False),
        sa.Column("tool_name", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_table(
        "agent_costs",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("meeting_id", uuid_type, sa.ForeignKey("meetings.id"), nullable=False),
        sa.Column("agent_id", uuid_type, sa.ForeignKey("agents.id"), nullable=False),
        sa.Column("model_name", sa.String(length=255), nullable=False),
        sa.Column("model_version", sa.String(length=255), nullable=False),
        sa.Column("input_tokens", sa.Integer(), nullable=False),
        sa.Column("output_tokens", sa.Integer(), nullable=False),
        sa.Column("cost", sa.Numeric(18, 6), nullable=False),
        sa.Column("duration_ms", sa.Integer(), nullable=False),
    )
    op.create_table(
        "meeting_costs",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("meeting_id", uuid_type, sa.ForeignKey("meetings.id"), nullable=False),
        sa.Column("total_cost", sa.Numeric(18, 6), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("meeting_costs")
    op.drop_table("agent_costs")
    op.drop_table("tool_traces")
    op.drop_table("report_versions")
    op.drop_table("reports")
