"""add research, memory, and tool gateway tables

Revision ID: 20240720_0003
Revises: 20240719_0002
Create Date: 2024-07-20 00:00:00
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op


revision = "20240720_0003"
down_revision = "20240719_0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    uuid_type = sa.String(length=36)

    op.create_table(
        "sources",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("source_type", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=512), nullable=False),
        sa.Column("url", sa.String(length=1024), nullable=True),
        sa.Column("publisher", sa.String(length=255), nullable=True),
        sa.Column("publication_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("trust_score", sa.Integer(), nullable=False),
        sa.Column("metadata_jsonb", sa.JSON(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_table(
        "documents",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("source_id", uuid_type, sa.ForeignKey("sources.id"), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column(
            "lifecycle_state",
            sa.Enum(
                "DISCOVERED",
                "INGESTED",
                "PROCESSED",
                "FACT_EXTRACTED",
                "LINKED",
                "ARCHIVED",
                name="document_lifecycle_state",
                native_enum=False,
            ),
            nullable=False,
        ),
        sa.Column("metadata_jsonb", sa.JSON(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_table(
        "facts",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("source_id", uuid_type, sa.ForeignKey("sources.id"), nullable=False),
        sa.Column("document_id", uuid_type, sa.ForeignKey("documents.id"), nullable=True),
        sa.Column("security_id", uuid_type, sa.ForeignKey("securities.id"), nullable=True),
        sa.Column("fact_text", sa.Text(), nullable=False),
        sa.Column(
            "category",
            sa.Enum(
                "financial",
                "management",
                "product",
                "regulatory",
                "macro",
                "market",
                "risk",
                name="fact_category",
                native_enum=False,
            ),
            nullable=False,
        ),
        sa.Column("confidence", sa.Integer(), nullable=False),
        sa.Column("trust_score", sa.Integer(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column("valid_from", sa.DateTime(timezone=True), nullable=True),
        sa.Column("valid_to", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_table(
        "ideas",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("source_type", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=512), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "DISCOVERED",
                "SCREENING",
                "PROMOTED",
                "REJECTED",
                name="idea_status",
                native_enum=False,
            ),
            nullable=False,
        ),
        sa.Column("discovery_score", sa.Integer(), nullable=False),
        sa.Column("security_id", uuid_type, sa.ForeignKey("securities.id"), nullable=True),
        sa.Column("thesis_id", uuid_type, sa.ForeignKey("theses.id"), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_table(
        "knowledge_entries",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column(
            "scope",
            sa.Enum(
                "working",
                "agent",
                "firm",
                name="memory_scope",
                native_enum=False,
            ),
            nullable=False,
        ),
        sa.Column(
            "category",
            sa.Enum(
                "observation",
                "lesson",
                "mistake",
                "success",
                "warning",
                "policy",
                "assumption",
                "pattern",
                name="memory_category",
                native_enum=False,
            ),
            nullable=False,
        ),
        sa.Column("title", sa.String(length=512), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("importance", sa.Integer(), nullable=False),
        sa.Column("confidence", sa.Integer(), nullable=False),
        sa.Column("owner_agent_id", uuid_type, sa.ForeignKey("agents.id"), nullable=True),
        sa.Column("meeting_id", uuid_type, sa.ForeignKey("meetings.id"), nullable=True),
        sa.Column("creator", sa.String(length=255), nullable=False),
        sa.Column("source", sa.String(length=512), nullable=True),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_table(
        "thesis_memory",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("thesis_id", uuid_type, sa.ForeignKey("theses.id"), nullable=False),
        sa.Column("memory_type", sa.String(length=64), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("creator", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_table(
        "fact_graph_edges",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("from_type", sa.String(length=64), nullable=False),
        sa.Column("from_id", uuid_type, nullable=False),
        sa.Column("to_type", sa.String(length=64), nullable=False),
        sa.Column("to_id", uuid_type, nullable=False),
        sa.Column("relationship", sa.String(length=64), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_table(
        "tool_permissions",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("role", sa.String(length=64), nullable=False),
        sa.Column("tool_name", sa.String(length=255), nullable=False),
        sa.Column("risk_level", sa.String(length=8), nullable=False),
    )
    op.create_table(
        "tool_invocations",
        sa.Column("id", uuid_type, primary_key=True),
        sa.Column("tool_name", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=64), nullable=False),
        sa.Column("risk_level", sa.String(length=8), nullable=False),
        sa.Column("meeting_id", uuid_type, sa.ForeignKey("meetings.id"), nullable=True),
        sa.Column("agent_id", uuid_type, sa.ForeignKey("agents.id"), nullable=True),
        sa.Column("request_payload", sa.JSON(), nullable=False),
        sa.Column("response_payload", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("latency_ms", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )


def downgrade() -> None:
    op.drop_table("tool_invocations")
    op.drop_table("tool_permissions")
    op.drop_table("fact_graph_edges")
    op.drop_table("thesis_memory")
    op.drop_table("knowledge_entries")
    op.drop_table("ideas")
    op.drop_table("facts")
    op.drop_table("documents")
    op.drop_table("sources")
