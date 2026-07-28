from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID, uuid4

from fintra_backend.contracts.events import DomainEventName
from fintra_backend.db.models import (
    FactGraphEdgeModel,
    KnowledgeEntryModel,
    ThesisMemoryModel,
)
from fintra_backend.db.repositories import (
    FactGraphEdgeRepository,
    KnowledgeEntryRepository,
    ThesisMemoryRepository,
)
from fintra_backend.domain.eventing import EventPublisher
from fintra_backend.domain.types import MemoryCategory, MemoryScope


class MemoryError(ValueError):
    """Raised when memory input is invalid."""


@dataclass(slots=True)
class MemoryService:
    knowledge_repository: KnowledgeEntryRepository
    thesis_memory_repository: ThesisMemoryRepository
    fact_graph_repository: FactGraphEdgeRepository
    event_publisher: EventPublisher

    def record_memory(
        self,
        *,
        scope: MemoryScope,
        category: MemoryCategory,
        title: str,
        content: str,
        creator: str,
        importance: int = 50,
        confidence: int = 50,
        owner_agent_id: UUID | None = None,
        meeting_id: UUID | None = None,
        source: str | None = None,
        reason: str | None = None,
    ) -> KnowledgeEntryModel:
        if not title.strip():
            raise MemoryError("Memory title must not be empty")
        if not content.strip():
            raise MemoryError("Memory content must not be empty")
        if scope is MemoryScope.WORKING and meeting_id is None:
            raise MemoryError("Working memory requires a meeting_id")
        if scope is MemoryScope.AGENT and owner_agent_id is None:
            raise MemoryError("Agent memory requires an owner_agent_id")

        entry = self.knowledge_repository.create(
            KnowledgeEntryModel(
                id=uuid4(),
                scope=scope,
                category=category,
                title=title,
                content=content,
                importance=max(0, min(100, importance)),
                confidence=max(0, min(100, confidence)),
                owner_agent_id=owner_agent_id,
                meeting_id=meeting_id,
                creator=creator,
                source=source,
                reason=reason,
                version=1,
                active=True,
            )
        )
        self.event_publisher.publish(
            domain_event_name=DomainEventName.MEMORY_RECORDED,
            aggregate_type="knowledge_entry",
            aggregate_id=entry.id,
            payload={
                "scope": scope.value,
                "category": category.value,
                "importance": entry.importance,
            },
        )
        return entry

    def record_thesis_memory(
        self,
        *,
        thesis_id: UUID,
        memory_type: str,
        content: str,
        creator: str,
    ) -> ThesisMemoryModel:
        if not content.strip():
            raise MemoryError("Thesis memory content must not be empty")
        return self.thesis_memory_repository.create(
            ThesisMemoryModel(
                id=uuid4(),
                thesis_id=thesis_id,
                memory_type=memory_type,
                content=content,
                creator=creator,
            )
        )

    def link(
        self,
        *,
        from_type: str,
        from_id: UUID,
        to_type: str,
        to_id: UUID,
        relationship: str,
    ) -> FactGraphEdgeModel:
        return self.fact_graph_repository.create(
            FactGraphEdgeModel(
                id=uuid4(),
                from_type=from_type,
                from_id=from_id,
                to_type=to_type,
                to_id=to_id,
                relationship=relationship,
            )
        )

    def working_memory(self, meeting_id: UUID) -> list[KnowledgeEntryModel]:
        return self.knowledge_repository.list_for_meeting(meeting_id)

    def firm_knowledge(
        self,
        *,
        category: MemoryCategory | None = None,
        limit: int | None = None,
    ) -> list[KnowledgeEntryModel]:
        return self.knowledge_repository.list_firm_knowledge(
            scope=MemoryScope.FIRM,
            category=category,
            limit=limit,
        )

    def agent_memory(
        self,
        *,
        limit: int | None = None,
    ) -> list[KnowledgeEntryModel]:
        return self.knowledge_repository.list_firm_knowledge(
            scope=MemoryScope.AGENT,
            limit=limit,
        )

    def thesis_memory(self, thesis_id: UUID) -> list[ThesisMemoryModel]:
        return self.thesis_memory_repository.list_for_thesis(thesis_id)

    def retrieve_context(
        self,
        *,
        meeting_id: UUID,
        top_k: int = 5,
    ) -> list[KnowledgeEntryModel]:
        """Hybrid retrieval blending meeting working memory and firm knowledge.

        Ranking approximates the spec's hybrid retrieval using importance,
        confidence, and recency, and returns the top-K entries.
        """
        entries = list(self.knowledge_repository.list_for_meeting(meeting_id))
        entries.extend(self.knowledge_repository.list_firm_knowledge(scope=MemoryScope.FIRM))
        entries.sort(
            key=lambda entry: (entry.importance, entry.confidence, entry.created_at),
            reverse=True,
        )
        return entries[:top_k]
