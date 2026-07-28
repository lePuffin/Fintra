from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID, uuid4

from fintra_backend.contracts.events import DomainEventName
from fintra_backend.db.models import (
    DocumentModel,
    FactModel,
    IdeaModel,
    SourceModel,
)
from fintra_backend.db.repositories import (
    DocumentRepository,
    FactRepository,
    IdeaRepository,
    SourceRepository,
)
from fintra_backend.domain.eventing import EventPublisher
from fintra_backend.domain.types import (
    DocumentLifecycleState,
    FactCategory,
    IdeaStatus,
)

# Trust scores by source type (spec 13 Trust Engine; configurable defaults).
DEFAULT_TRUST_SCORES: dict[str, int] = {
    "sec_filing": 100,
    "company_ir": 95,
    "reuters": 90,
    "news": 75,
    "analyst_report": 70,
    "earnings_transcript": 85,
    "economic_data": 90,
    "social_media": 40,
    "human": 100,
}


@dataclass(slots=True)
class IngestionResult:
    source: SourceModel
    document: DocumentModel


class ResearchIngestionError(ValueError):
    """Raised when research ingestion input is invalid."""


@dataclass(slots=True)
class ResearchIngestionService:
    source_repository: SourceRepository
    document_repository: DocumentRepository
    fact_repository: FactRepository
    idea_repository: IdeaRepository
    event_publisher: EventPublisher

    def trust_score_for(self, source_type: str) -> int:
        return DEFAULT_TRUST_SCORES.get(source_type, 50)

    def ingest_source(
        self,
        *,
        source_type: str,
        title: str,
        content: str,
        url: str | None = None,
        publisher: str | None = None,
        publication_date: datetime | None = None,
        trust_score: int | None = None,
        metadata: dict[str, object] | None = None,
    ) -> IngestionResult:
        if not title.strip():
            raise ResearchIngestionError("Source title must not be empty")
        if not content.strip():
            raise ResearchIngestionError("Document content must not be empty")

        resolved_trust = trust_score if trust_score is not None else self.trust_score_for(source_type)
        source = self.source_repository.create(
            SourceModel(
                id=uuid4(),
                source_type=source_type,
                title=title,
                url=url,
                publisher=publisher,
                publication_date=publication_date,
                trust_score=resolved_trust,
                metadata_jsonb=metadata or {},
            )
        )
        document = self.document_repository.create(
            DocumentModel(
                id=uuid4(),
                source_id=source.id,
                content=content,
                lifecycle_state=DocumentLifecycleState.INGESTED,
                metadata_jsonb=metadata or {},
            )
        )

        self.event_publisher.publish(
            domain_event_name=DomainEventName.RESEARCH_DOCUMENT_INGESTED,
            aggregate_type="document",
            aggregate_id=document.id,
            payload={
                "source_id": str(source.id),
                "source_type": source_type,
                "trust_score": resolved_trust,
            },
        )
        return IngestionResult(source=source, document=document)

    def extract_fact(
        self,
        *,
        source_id: UUID,
        fact_text: str,
        category: FactCategory,
        extraction_confidence: int,
        document_id: UUID | None = None,
        security_id: UUID | None = None,
        valid_from: datetime | None = None,
        valid_to: datetime | None = None,
    ) -> FactModel:
        if not fact_text.strip():
            raise ResearchIngestionError("Fact text must not be empty")
        source = self.source_repository.get(source_id)
        if source is None:
            raise ResearchIngestionError(f"Source {source_id} does not exist")

        confidence = self._compute_fact_confidence(source.trust_score, extraction_confidence)
        fact = self.fact_repository.create(
            FactModel(
                id=uuid4(),
                source_id=source_id,
                document_id=document_id,
                security_id=security_id,
                fact_text=fact_text,
                category=category,
                confidence=confidence,
                trust_score=source.trust_score,
                version=1,
                active=True,
                valid_from=valid_from,
                valid_to=valid_to,
            )
        )
        if document_id is not None:
            document = self.document_repository.get(document_id)
            if document is not None:
                document.lifecycle_state = DocumentLifecycleState.FACT_EXTRACTED
                self.document_repository.update(document)

        self.event_publisher.publish(
            domain_event_name=DomainEventName.RESEARCH_FACT_EXTRACTED,
            aggregate_type="fact",
            aggregate_id=fact.id,
            payload={
                "source_id": str(source_id),
                "category": category.value,
                "confidence": confidence,
            },
        )
        return fact

    def create_discovery_candidate(
        self,
        *,
        source_type: str,
        title: str,
        description: str,
        security_id: UUID | None = None,
        source_quality: int = 50,
        novelty: int = 50,
        impact: int = 50,
        relevance: int = 50,
        cross_confirmation: int = 50,
    ) -> IdeaModel:
        if not title.strip():
            raise ResearchIngestionError("Idea title must not be empty")
        discovery_score = self._compute_discovery_score(
            source_quality=source_quality,
            novelty=novelty,
            impact=impact,
            relevance=relevance,
            cross_confirmation=cross_confirmation,
        )
        idea = self.idea_repository.create(
            IdeaModel(
                id=uuid4(),
                source_type=source_type,
                title=title,
                description=description,
                status=IdeaStatus.DISCOVERED,
                discovery_score=discovery_score,
                security_id=security_id,
            )
        )
        self.event_publisher.publish(
            domain_event_name=DomainEventName.RESEARCH_LEAD_CREATED,
            aggregate_type="idea",
            aggregate_id=idea.id,
            payload={
                "discovery_score": discovery_score,
                "status": idea.status.value,
            },
        )
        return idea

    def screen_candidate(
        self,
        *,
        idea_id: UUID,
        promotion_threshold: int = 60,
    ) -> IdeaModel:
        idea = self.idea_repository.get(idea_id)
        if idea is None:
            raise ResearchIngestionError(f"Idea {idea_id} does not exist")
        if idea.discovery_score >= promotion_threshold:
            idea.status = IdeaStatus.PROMOTED
        else:
            idea.status = IdeaStatus.SCREENING
        updated = self.idea_repository.update(idea)
        self.event_publisher.publish(
            domain_event_name=DomainEventName.RESEARCH_LEAD_CREATED,
            aggregate_type="idea",
            aggregate_id=updated.id,
            payload={
                "discovery_score": updated.discovery_score,
                "status": updated.status.value,
            },
        )
        return updated

    def link_idea_to_thesis(self, *, idea_id: UUID, thesis_id: UUID) -> IdeaModel:
        idea = self.idea_repository.get(idea_id)
        if idea is None:
            raise ResearchIngestionError(f"Idea {idea_id} does not exist")
        idea.thesis_id = thesis_id
        idea.status = IdeaStatus.PROMOTED
        return self.idea_repository.update(idea)

    @staticmethod
    def _compute_fact_confidence(trust_score: int, extraction_confidence: int) -> int:
        blended = round((trust_score * 0.6) + (extraction_confidence * 0.4))
        return max(0, min(100, blended))

    @staticmethod
    def _compute_discovery_score(
        *,
        source_quality: int,
        novelty: int,
        impact: int,
        relevance: int,
        cross_confirmation: int,
    ) -> int:
        weighted = (
            source_quality * 0.25
            + novelty * 0.2
            + impact * 0.25
            + relevance * 0.2
            + cross_confirmation * 0.1
        )
        return max(0, min(100, round(weighted)))
