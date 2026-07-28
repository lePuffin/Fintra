from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session, sessionmaker

from fintra_backend.db.models import (
    AgentCostModel,
    DocumentModel,
    EventModel,
    ExecutionModel,
    FactGraphEdgeModel,
    FactModel,
    IdeaModel,
    KnowledgeEntryModel,
    MeetingCostModel,
    MeetingDecisionModel,
    MeetingMessageModel,
    MeetingModel,
    MeetingParticipantModel,
    MeetingVoteModel,
    OrderModel,
    PositionModel,
    ReportModel,
    ReportVersionModel,
    SourceModel,
    ThesisMemoryModel,
    ThesisModel,
    ThesisVersionModel,
    ToolInvocationModel,
    ToolPermissionModel,
    ToolTraceModel,
)
from fintra_backend.domain.types import MemoryCategory, MemoryScope


class BaseRepository:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    @contextmanager
    def session_scope(self) -> Iterator[Session]:
        session = self._session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()


class ThesisRepository(BaseRepository):
    def create(self, thesis: ThesisModel) -> ThesisModel:
        with self.session_scope() as session:
            session.add(thesis)
            session.flush()
            session.refresh(thesis)
            session.expunge(thesis)
            return thesis

    def get(self, thesis_id: UUID) -> ThesisModel | None:
        with self.session_scope() as session:
            thesis = session.get(ThesisModel, thesis_id)
            if thesis is not None:
                session.expunge(thesis)
            return thesis

    def list_all(self) -> list[ThesisModel]:
        with self.session_scope() as session:
            statement: Select[tuple[ThesisModel]] = select(ThesisModel).order_by(ThesisModel.id)
            theses = list(session.scalars(statement))
            for thesis in theses:
                session.expunge(thesis)
            return theses

    def update(self, thesis: ThesisModel) -> ThesisModel:
        with self.session_scope() as session:
            merged = session.merge(thesis)
            session.flush()
            session.refresh(merged)
            session.expunge(merged)
            return merged


class ThesisVersionRepository(BaseRepository):
    def create(self, thesis_version: ThesisVersionModel) -> ThesisVersionModel:
        with self.session_scope() as session:
            session.add(thesis_version)
            session.flush()
            session.refresh(thesis_version)
            session.expunge(thesis_version)
            return thesis_version

    def list_for_thesis(self, thesis_id: UUID) -> list[ThesisVersionModel]:
        with self.session_scope() as session:
            statement: Select[tuple[ThesisVersionModel]] = select(ThesisVersionModel).where(
                ThesisVersionModel.thesis_id == thesis_id
            ).order_by(ThesisVersionModel.version_number)
            thesis_versions = list(session.scalars(statement))
            for thesis_version in thesis_versions:
                session.expunge(thesis_version)
            return thesis_versions


class MeetingRepository(BaseRepository):
    def create(self, meeting: MeetingModel) -> MeetingModel:
        with self.session_scope() as session:
            session.add(meeting)
            session.flush()
            session.refresh(meeting)
            session.expunge(meeting)
            return meeting

    def get(self, meeting_id: UUID) -> MeetingModel | None:
        with self.session_scope() as session:
            meeting = session.get(MeetingModel, meeting_id)
            if meeting is not None:
                session.expunge(meeting)
            return meeting

    def list_all(self) -> list[MeetingModel]:
        with self.session_scope() as session:
            statement: Select[tuple[MeetingModel]] = select(MeetingModel).order_by(MeetingModel.id)
            meetings = list(session.scalars(statement))
            for meeting in meetings:
                session.expunge(meeting)
            return meetings

    def update(self, meeting: MeetingModel) -> MeetingModel:
        with self.session_scope() as session:
            merged = session.merge(meeting)
            session.flush()
            session.refresh(merged)
            session.expunge(merged)
            return merged


class MeetingParticipantRepository(BaseRepository):
    def create_many(self, participants: list[MeetingParticipantModel]) -> list[MeetingParticipantModel]:
        with self.session_scope() as session:
            session.add_all(participants)
            session.flush()
            for participant in participants:
                session.refresh(participant)
                session.expunge(participant)
            return participants

    def list_for_meeting(self, meeting_id: UUID) -> list[MeetingParticipantModel]:
        with self.session_scope() as session:
            statement: Select[tuple[MeetingParticipantModel]] = select(MeetingParticipantModel).where(
                MeetingParticipantModel.meeting_id == meeting_id
            )
            participants = list(session.scalars(statement))
            for participant in participants:
                session.expunge(participant)
            return participants


class MeetingMessageRepository(BaseRepository):
    def create(self, message: MeetingMessageModel) -> MeetingMessageModel:
        with self.session_scope() as session:
            session.add(message)
            session.flush()
            session.refresh(message)
            session.expunge(message)
            return message

    def list_for_meeting(self, meeting_id: UUID) -> list[MeetingMessageModel]:
        with self.session_scope() as session:
            statement: Select[tuple[MeetingMessageModel]] = select(MeetingMessageModel).where(
                MeetingMessageModel.meeting_id == meeting_id
            )
            messages = list(session.scalars(statement))
            for message in messages:
                session.expunge(message)
            return messages


class VoteRepository(BaseRepository):
    def create(self, vote: MeetingVoteModel) -> MeetingVoteModel:
        with self.session_scope() as session:
            session.add(vote)
            session.flush()
            session.refresh(vote)
            session.expunge(vote)
            return vote

    def list_for_meeting(self, meeting_id: UUID) -> list[MeetingVoteModel]:
        with self.session_scope() as session:
            statement: Select[tuple[MeetingVoteModel]] = select(MeetingVoteModel).where(
                MeetingVoteModel.meeting_id == meeting_id
            )
            votes = list(session.scalars(statement))
            for vote in votes:
                session.expunge(vote)
            return votes


class DecisionRepository(BaseRepository):
    def create(self, decision: MeetingDecisionModel) -> MeetingDecisionModel:
        with self.session_scope() as session:
            session.add(decision)
            session.flush()
            session.refresh(decision)
            session.expunge(decision)
            return decision

    def list_for_meeting(self, meeting_id: UUID) -> list[MeetingDecisionModel]:
        with self.session_scope() as session:
            statement: Select[tuple[MeetingDecisionModel]] = select(MeetingDecisionModel).where(
                MeetingDecisionModel.meeting_id == meeting_id
            )
            decisions = list(session.scalars(statement))
            for decision in decisions:
                session.expunge(decision)
            return decisions


class EventRepository(BaseRepository):
    def append(self, event: EventModel) -> EventModel:
        with self.session_scope() as session:
            session.add(event)
            session.flush()
            session.refresh(event)
            session.expunge(event)
            return event

    def list_for_aggregate(self, aggregate_id: UUID) -> list[EventModel]:
        with self.session_scope() as session:
            statement: Select[tuple[EventModel]] = select(EventModel).where(
                EventModel.aggregate_id == aggregate_id
            )
            events = list(session.scalars(statement))
            for event in events:
                session.expunge(event)
            return events


class PositionRepository(BaseRepository):
    def create(self, position: PositionModel) -> PositionModel:
        with self.session_scope() as session:
            session.add(position)
            session.flush()
            session.refresh(position)
            session.expunge(position)
            return position

    def update(self, position: PositionModel) -> PositionModel:
        with self.session_scope() as session:
            merged = session.merge(position)
            session.flush()
            session.refresh(merged)
            session.expunge(merged)
            return merged

    def get(self, position_id: UUID) -> PositionModel | None:
        with self.session_scope() as session:
            position = session.get(PositionModel, position_id)
            if position is not None:
                session.expunge(position)
            return position

    def list_for_portfolio(self, portfolio_id: UUID) -> list[PositionModel]:
        with self.session_scope() as session:
            statement: Select[tuple[PositionModel]] = select(PositionModel).where(
                PositionModel.portfolio_id == portfolio_id
            )
            positions = list(session.scalars(statement))
            for position in positions:
                session.expunge(position)
            return positions


class OrderRepository(BaseRepository):
    def create(self, order: OrderModel) -> OrderModel:
        with self.session_scope() as session:
            session.add(order)
            session.flush()
            session.refresh(order)
            session.expunge(order)
            return order

    def update(self, order: OrderModel) -> OrderModel:
        with self.session_scope() as session:
            merged = session.merge(order)
            session.flush()
            session.refresh(merged)
            session.expunge(merged)
            return merged


class ExecutionRepository(BaseRepository):
    def create(self, execution: ExecutionModel) -> ExecutionModel:
        with self.session_scope() as session:
            session.add(execution)
            session.flush()
            session.refresh(execution)
            session.expunge(execution)
            return execution


class ReportRepository(BaseRepository):
    def create(self, report: ReportModel) -> ReportModel:
        with self.session_scope() as session:
            session.add(report)
            session.flush()
            session.refresh(report)
            session.expunge(report)
            return report

    def update(self, report: ReportModel) -> ReportModel:
        with self.session_scope() as session:
            merged = session.merge(report)
            session.flush()
            session.refresh(merged)
            session.expunge(merged)
            return merged

    def get(self, report_id: UUID) -> ReportModel | None:
        with self.session_scope() as session:
            report = session.get(ReportModel, report_id)
            if report is not None:
                session.expunge(report)
            return report

    def get_for_meeting(self, meeting_id: UUID) -> ReportModel | None:
        with self.session_scope() as session:
            statement: Select[tuple[ReportModel]] = select(ReportModel).where(
                ReportModel.meeting_id == meeting_id
            )
            report = session.scalars(statement).first()
            if report is not None:
                session.expunge(report)
            return report

    def list_all(self) -> list[ReportModel]:
        with self.session_scope() as session:
            statement: Select[tuple[ReportModel]] = select(ReportModel).order_by(ReportModel.id)
            reports = list(session.scalars(statement))
            for report in reports:
                session.expunge(report)
            return reports

    def add_version(self, version: ReportVersionModel) -> ReportVersionModel:
        with self.session_scope() as session:
            session.add(version)
            session.flush()
            session.refresh(version)
            session.expunge(version)
            return version

    def list_versions(self, report_id: UUID) -> list[ReportVersionModel]:
        with self.session_scope() as session:
            statement: Select[tuple[ReportVersionModel]] = select(ReportVersionModel).where(
                ReportVersionModel.report_id == report_id
            ).order_by(ReportVersionModel.version_number)
            versions = list(session.scalars(statement))
            for version in versions:
                session.expunge(version)
            return versions

    def get_version(self, report_id: UUID, version_number: int) -> ReportVersionModel | None:
        with self.session_scope() as session:
            statement: Select[tuple[ReportVersionModel]] = select(ReportVersionModel).where(
                ReportVersionModel.report_id == report_id,
                ReportVersionModel.version_number == version_number,
            )
            version = session.scalars(statement).first()
            if version is not None:
                session.expunge(version)
            return version


class ToolTraceRepository(BaseRepository):
    def create(self, trace: ToolTraceModel) -> ToolTraceModel:
        with self.session_scope() as session:
            session.add(trace)
            session.flush()
            session.refresh(trace)
            session.expunge(trace)
            return trace

    def list_for_meeting(self, meeting_id: UUID) -> list[ToolTraceModel]:
        with self.session_scope() as session:
            statement: Select[tuple[ToolTraceModel]] = select(ToolTraceModel).where(
                ToolTraceModel.meeting_id == meeting_id
            ).order_by(ToolTraceModel.created_at)
            traces = list(session.scalars(statement))
            for trace in traces:
                session.expunge(trace)
            return traces


class AgentCostRepository(BaseRepository):
    def create(self, cost: AgentCostModel) -> AgentCostModel:
        with self.session_scope() as session:
            session.add(cost)
            session.flush()
            session.refresh(cost)
            session.expunge(cost)
            return cost

    def list_for_meeting(self, meeting_id: UUID) -> list[AgentCostModel]:
        with self.session_scope() as session:
            statement: Select[tuple[AgentCostModel]] = select(AgentCostModel).where(
                AgentCostModel.meeting_id == meeting_id
            ).order_by(AgentCostModel.id)
            costs = list(session.scalars(statement))
            for cost in costs:
                session.expunge(cost)
            return costs


class MeetingCostRepository(BaseRepository):
    def upsert(self, meeting_cost: MeetingCostModel) -> MeetingCostModel:
        with self.session_scope() as session:
            statement: Select[tuple[MeetingCostModel]] = select(MeetingCostModel).where(
                MeetingCostModel.meeting_id == meeting_cost.meeting_id
            )
            existing = session.scalars(statement).first()
            if existing is not None:
                existing.total_cost = meeting_cost.total_cost
                session.flush()
                session.refresh(existing)
                session.expunge(existing)
                return existing
            session.add(meeting_cost)
            session.flush()
            session.refresh(meeting_cost)
            session.expunge(meeting_cost)
            return meeting_cost

    def get_for_meeting(self, meeting_id: UUID) -> MeetingCostModel | None:
        with self.session_scope() as session:
            statement: Select[tuple[MeetingCostModel]] = select(MeetingCostModel).where(
                MeetingCostModel.meeting_id == meeting_id
            )
            meeting_cost = session.scalars(statement).first()
            if meeting_cost is not None:
                session.expunge(meeting_cost)
            return meeting_cost


class SourceRepository(BaseRepository):
    def create(self, source: SourceModel) -> SourceModel:
        with self.session_scope() as session:
            session.add(source)
            session.flush()
            session.refresh(source)
            session.expunge(source)
            return source

    def get(self, source_id: UUID) -> SourceModel | None:
        with self.session_scope() as session:
            source = session.get(SourceModel, source_id)
            if source is not None:
                session.expunge(source)
            return source

    def list_all(self) -> list[SourceModel]:
        with self.session_scope() as session:
            statement: Select[tuple[SourceModel]] = select(SourceModel).order_by(
                SourceModel.created_at
            )
            sources = list(session.scalars(statement))
            for source in sources:
                session.expunge(source)
            return sources


class DocumentRepository(BaseRepository):
    def create(self, document: DocumentModel) -> DocumentModel:
        with self.session_scope() as session:
            session.add(document)
            session.flush()
            session.refresh(document)
            session.expunge(document)
            return document

    def update(self, document: DocumentModel) -> DocumentModel:
        with self.session_scope() as session:
            merged = session.merge(document)
            session.flush()
            session.refresh(merged)
            session.expunge(merged)
            return merged

    def get(self, document_id: UUID) -> DocumentModel | None:
        with self.session_scope() as session:
            document = session.get(DocumentModel, document_id)
            if document is not None:
                session.expunge(document)
            return document

    def list_for_source(self, source_id: UUID) -> list[DocumentModel]:
        with self.session_scope() as session:
            statement: Select[tuple[DocumentModel]] = (
                select(DocumentModel)
                .where(DocumentModel.source_id == source_id)
                .order_by(DocumentModel.created_at)
            )
            documents = list(session.scalars(statement))
            for document in documents:
                session.expunge(document)
            return documents


class FactRepository(BaseRepository):
    def create(self, fact: FactModel) -> FactModel:
        with self.session_scope() as session:
            session.add(fact)
            session.flush()
            session.refresh(fact)
            session.expunge(fact)
            return fact

    def get(self, fact_id: UUID) -> FactModel | None:
        with self.session_scope() as session:
            fact = session.get(FactModel, fact_id)
            if fact is not None:
                session.expunge(fact)
            return fact

    def list_for_security(self, security_id: UUID) -> list[FactModel]:
        with self.session_scope() as session:
            statement: Select[tuple[FactModel]] = (
                select(FactModel)
                .where(FactModel.security_id == security_id)
                .order_by(FactModel.created_at)
            )
            facts = list(session.scalars(statement))
            for fact in facts:
                session.expunge(fact)
            return facts

    def list_for_source(self, source_id: UUID) -> list[FactModel]:
        with self.session_scope() as session:
            statement: Select[tuple[FactModel]] = (
                select(FactModel)
                .where(FactModel.source_id == source_id)
                .order_by(FactModel.created_at)
            )
            facts = list(session.scalars(statement))
            for fact in facts:
                session.expunge(fact)
            return facts


class IdeaRepository(BaseRepository):
    def create(self, idea: IdeaModel) -> IdeaModel:
        with self.session_scope() as session:
            session.add(idea)
            session.flush()
            session.refresh(idea)
            session.expunge(idea)
            return idea

    def update(self, idea: IdeaModel) -> IdeaModel:
        with self.session_scope() as session:
            merged = session.merge(idea)
            session.flush()
            session.refresh(merged)
            session.expunge(merged)
            return merged

    def get(self, idea_id: UUID) -> IdeaModel | None:
        with self.session_scope() as session:
            idea = session.get(IdeaModel, idea_id)
            if idea is not None:
                session.expunge(idea)
            return idea

    def list_all(self) -> list[IdeaModel]:
        with self.session_scope() as session:
            statement: Select[tuple[IdeaModel]] = select(IdeaModel).order_by(
                IdeaModel.discovery_score.desc(), IdeaModel.created_at
            )
            ideas = list(session.scalars(statement))
            for idea in ideas:
                session.expunge(idea)
            return ideas


class KnowledgeEntryRepository(BaseRepository):
    def create(self, entry: KnowledgeEntryModel) -> KnowledgeEntryModel:
        with self.session_scope() as session:
            session.add(entry)
            session.flush()
            session.refresh(entry)
            session.expunge(entry)
            return entry

    def get(self, entry_id: UUID) -> KnowledgeEntryModel | None:
        with self.session_scope() as session:
            entry = session.get(KnowledgeEntryModel, entry_id)
            if entry is not None:
                session.expunge(entry)
            return entry

    def list_for_meeting(self, meeting_id: UUID) -> list[KnowledgeEntryModel]:
        with self.session_scope() as session:
            statement: Select[tuple[KnowledgeEntryModel]] = (
                select(KnowledgeEntryModel)
                .where(
                    KnowledgeEntryModel.meeting_id == meeting_id,
                    KnowledgeEntryModel.active.is_(True),
                )
                .order_by(
                    KnowledgeEntryModel.importance.desc(),
                    KnowledgeEntryModel.created_at,
                )
            )
            entries = list(session.scalars(statement))
            for entry in entries:
                session.expunge(entry)
            return entries

    def list_firm_knowledge(
        self,
        *,
        scope: MemoryScope,
        category: MemoryCategory | None = None,
        limit: int | None = None,
    ) -> list[KnowledgeEntryModel]:
        with self.session_scope() as session:
            statement: Select[tuple[KnowledgeEntryModel]] = select(KnowledgeEntryModel).where(
                KnowledgeEntryModel.scope == scope,
                KnowledgeEntryModel.active.is_(True),
            )
            if category is not None:
                statement = statement.where(KnowledgeEntryModel.category == category)
            statement = statement.order_by(
                KnowledgeEntryModel.importance.desc(),
                KnowledgeEntryModel.confidence.desc(),
                KnowledgeEntryModel.created_at,
            )
            if limit is not None:
                statement = statement.limit(limit)
            entries = list(session.scalars(statement))
            for entry in entries:
                session.expunge(entry)
            return entries


class ThesisMemoryRepository(BaseRepository):
    def create(self, memory: ThesisMemoryModel) -> ThesisMemoryModel:
        with self.session_scope() as session:
            session.add(memory)
            session.flush()
            session.refresh(memory)
            session.expunge(memory)
            return memory

    def list_for_thesis(self, thesis_id: UUID) -> list[ThesisMemoryModel]:
        with self.session_scope() as session:
            statement: Select[tuple[ThesisMemoryModel]] = (
                select(ThesisMemoryModel)
                .where(ThesisMemoryModel.thesis_id == thesis_id)
                .order_by(ThesisMemoryModel.created_at)
            )
            memories = list(session.scalars(statement))
            for memory in memories:
                session.expunge(memory)
            return memories


class FactGraphEdgeRepository(BaseRepository):
    def create(self, edge: FactGraphEdgeModel) -> FactGraphEdgeModel:
        with self.session_scope() as session:
            session.add(edge)
            session.flush()
            session.refresh(edge)
            session.expunge(edge)
            return edge

    def list_from(self, from_type: str, from_id: UUID) -> list[FactGraphEdgeModel]:
        with self.session_scope() as session:
            statement: Select[tuple[FactGraphEdgeModel]] = (
                select(FactGraphEdgeModel)
                .where(
                    FactGraphEdgeModel.from_type == from_type,
                    FactGraphEdgeModel.from_id == from_id,
                )
                .order_by(FactGraphEdgeModel.created_at)
            )
            edges = list(session.scalars(statement))
            for edge in edges:
                session.expunge(edge)
            return edges

    def list_to(self, to_type: str, to_id: UUID) -> list[FactGraphEdgeModel]:
        with self.session_scope() as session:
            statement: Select[tuple[FactGraphEdgeModel]] = (
                select(FactGraphEdgeModel)
                .where(
                    FactGraphEdgeModel.to_type == to_type,
                    FactGraphEdgeModel.to_id == to_id,
                )
                .order_by(FactGraphEdgeModel.created_at)
            )
            edges = list(session.scalars(statement))
            for edge in edges:
                session.expunge(edge)
            return edges


class ToolPermissionRepository(BaseRepository):
    def create(self, permission: ToolPermissionModel) -> ToolPermissionModel:
        with self.session_scope() as session:
            session.add(permission)
            session.flush()
            session.refresh(permission)
            session.expunge(permission)
            return permission

    def get_for_role_and_tool(
        self,
        role: str,
        tool_name: str,
    ) -> ToolPermissionModel | None:
        with self.session_scope() as session:
            statement: Select[tuple[ToolPermissionModel]] = select(ToolPermissionModel).where(
                ToolPermissionModel.role == role,
                ToolPermissionModel.tool_name == tool_name,
            )
            permission = session.scalars(statement).first()
            if permission is not None:
                session.expunge(permission)
            return permission

    def list_all(self) -> list[ToolPermissionModel]:
        with self.session_scope() as session:
            statement: Select[tuple[ToolPermissionModel]] = select(ToolPermissionModel).order_by(
                ToolPermissionModel.role, ToolPermissionModel.tool_name
            )
            permissions = list(session.scalars(statement))
            for permission in permissions:
                session.expunge(permission)
            return permissions


class ToolInvocationRepository(BaseRepository):
    def create(self, invocation: ToolInvocationModel) -> ToolInvocationModel:
        with self.session_scope() as session:
            session.add(invocation)
            session.flush()
            session.refresh(invocation)
            session.expunge(invocation)
            return invocation

    def list_for_meeting(self, meeting_id: UUID) -> list[ToolInvocationModel]:
        with self.session_scope() as session:
            statement: Select[tuple[ToolInvocationModel]] = (
                select(ToolInvocationModel)
                .where(ToolInvocationModel.meeting_id == meeting_id)
                .order_by(ToolInvocationModel.created_at)
            )
            invocations = list(session.scalars(statement))
            for invocation in invocations:
                session.expunge(invocation)
            return invocations

    def list_all(self) -> list[ToolInvocationModel]:
        with self.session_scope() as session:
            statement: Select[tuple[ToolInvocationModel]] = select(ToolInvocationModel).order_by(
                ToolInvocationModel.created_at
            )
            invocations = list(session.scalars(statement))
            for invocation in invocations:
                session.expunge(invocation)
            return invocations
