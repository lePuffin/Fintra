from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class ServiceDescriptor:
    """Describes a logical bounded context within the modular-monolith backend.

    The system is deployed as a single application today, but each bounded
    context is an independently reasoned-about service with a stable capability
    surface. This registry makes those service boundaries explicit so they can
    be split into separate deployables when scaling requires it.
    """

    name: str
    description: str
    capabilities: tuple[str, ...]


SERVICE_REGISTRY: tuple[ServiceDescriptor, ...] = (
    ServiceDescriptor(
        name="theses",
        description="Investment thesis lifecycle and versioning.",
        capabilities=("create_thesis", "transition_status", "version_history"),
    ),
    ServiceDescriptor(
        name="meetings",
        description="Meeting orchestration, participation, voting, and decisions.",
        capabilities=("create_meeting", "cast_vote", "create_decision", "history"),
    ),
    ServiceDescriptor(
        name="reporting",
        description="Versioned meeting report generation and retrieval.",
        capabilities=("generate_report", "list_reports", "report_versions"),
    ),
    ServiceDescriptor(
        name="portfolio",
        description="Position tracking and exposure snapshots.",
        capabilities=("list_positions", "exposure_snapshot"),
    ),
    ServiceDescriptor(
        name="research",
        description="Source/document/fact ingestion and discovery lead screening.",
        capabilities=("ingest_source", "extract_fact", "create_lead", "screen_lead"),
    ),
    ServiceDescriptor(
        name="memory",
        description="Working, agent, and firm knowledge with thesis memory and fact graph.",
        capabilities=("record_memory", "retrieve_context", "firm_knowledge"),
    ),
    ServiceDescriptor(
        name="tool_gateway",
        description="Role-gated tool execution with audit trail.",
        capabilities=("execute", "check_permission", "audit_trail"),
    ),
    ServiceDescriptor(
        name="observability",
        description="Cost aggregation and operational metrics.",
        capabilities=("meeting_cost", "cost_by_agent"),
    ),
)


def registry_summary() -> list[dict[str, object]]:
    return [
        {
            "name": service.name,
            "description": service.description,
            "capabilities": list(service.capabilities),
        }
        for service in SERVICE_REGISTRY
    ]
