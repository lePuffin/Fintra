from __future__ import annotations

from contextlib import contextmanager
from collections.abc import Iterator
from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session, sessionmaker

from fintra_backend.db.models import (
    EventModel,
    ExecutionModel,
    MeetingDecisionModel,
    MeetingMessageModel,
    MeetingModel,
    MeetingParticipantModel,
    MeetingVoteModel,
    OrderModel,
    PositionModel,
    ThesisModel,
    ThesisVersionModel,
)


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