from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, ConfigDict, Field

from fintra_backend.contracts.dtos import DecisionDTO, MeetingDTO, ThesisDTO, VoteDTO
from fintra_backend.contracts.enums import DecisionType, VoteType
from fintra_backend.contracts.events import ApiEventName
from fintra_backend.db.repositories import (
    DecisionRepository,
    MeetingMessageRepository,
    MeetingParticipantRepository,
    MeetingRepository,
    ThesisRepository,
    ThesisVersionRepository,
    VoteRepository,
)
from fintra_backend.db.session import create_session_factory
from fintra_backend.domain.services import (
    DecisionService,
    MeetingService,
    ThesisService,
    VoteService,
)


class ApiModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CreateThesisRequest(ApiModel):
    portfolio_id: UUID


class CreateMeetingRequest(ApiModel):
    constitution_id: UUID
    portfolio_id: UUID
    meeting_type: str
    trigger_type: str
    participant_ids: list[UUID] = Field(default_factory=list)


class RequestDecisionPayload(ApiModel):
    thesis_id: UUID
    actor_role: str
    decision_type: DecisionType
    confidence: int = Field(ge=0, le=100)
    rationale: str
    position_size: Decimal | None = None


class CastVoteRequest(ApiModel):
    agent_id: UUID
    vote: VoteType
    confidence: int = Field(ge=0, le=100)


class WebSocketEvent(ApiModel):
    topic: str
    event_name: str
    payload: dict[str, object]


class MeetingHistoryEntry(ApiModel):
    entry_type: str
    agent_id: UUID | None = None
    content: str | None = None
    message_type: str | None = None
    vote: VoteType | None = None
    confidence: int | None = None
    decision_type: DecisionType | None = None
    rationale: str | None = None


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: set[WebSocket] = set()
        self.messages: list[WebSocketEvent] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        self._connections.discard(websocket)

    async def broadcast(self, event: WebSocketEvent) -> None:
        self.messages.append(event)
        stale: list[WebSocket] = []
        for connection in self._connections:
            try:
                await connection.send_json(event.model_dump(mode="json"))
            except RuntimeError:
                stale.append(connection)
        for connection in stale:
            self.disconnect(connection)


@dataclass(slots=True)
class ApplicationState:
    thesis_repository: ThesisRepository
    thesis_version_repository: ThesisVersionRepository
    meeting_repository: MeetingRepository
    participant_repository: MeetingParticipantRepository
    message_repository: MeetingMessageRepository
    vote_repository: VoteRepository
    decision_repository: DecisionRepository
    thesis_service: ThesisService
    meeting_service: MeetingService
    vote_service: VoteService
    decision_service: DecisionService
    websocket_manager: ConnectionManager


def create_application_state(database_url: str = "sqlite:///./data/fintra.db") -> ApplicationState:
    session_factory = create_session_factory(database_url)
    thesis_repository = ThesisRepository(session_factory)
    thesis_version_repository = ThesisVersionRepository(session_factory)
    meeting_repository = MeetingRepository(session_factory)
    participant_repository = MeetingParticipantRepository(session_factory)
    message_repository = MeetingMessageRepository(session_factory)
    vote_repository = VoteRepository(session_factory)
    decision_repository = DecisionRepository(session_factory)
    thesis_service = ThesisService(thesis_repository, thesis_version_repository)
    meeting_service = MeetingService(meeting_repository, participant_repository, message_repository)
    vote_service = VoteService(vote_repository)
    decision_service = DecisionService(decision_repository, thesis_service, meeting_service)
    return ApplicationState(
        thesis_repository=thesis_repository,
        thesis_version_repository=thesis_version_repository,
        meeting_repository=meeting_repository,
        participant_repository=participant_repository,
        message_repository=message_repository,
        vote_repository=vote_repository,
        decision_repository=decision_repository,
        thesis_service=thesis_service,
        meeting_service=meeting_service,
        vote_service=vote_service,
        decision_service=decision_service,
        websocket_manager=ConnectionManager(),
    )


def create_router(state: ApplicationState) -> APIRouter:
    router = APIRouter(prefix="/api/v1")

    @router.post("/theses", response_model=ThesisDTO)
    def create_thesis(request: CreateThesisRequest) -> ThesisDTO:
        thesis = state.thesis_service.create_thesis(request.portfolio_id)
        return ThesisDTO(
            id=thesis.id,
            portfolio_id=thesis.portfolio_id,
            status=thesis.status,
            current_version=thesis.current_version,
        )

    @router.get("/theses", response_model=list[ThesisDTO])
    def list_theses() -> list[ThesisDTO]:
        return [
            ThesisDTO(
                id=thesis.id,
                portfolio_id=thesis.portfolio_id,
                status=thesis.status,
                current_version=thesis.current_version,
            )
            for thesis in state.thesis_repository.list_all()
        ]

    @router.get("/theses/{thesis_id}", response_model=ThesisDTO)
    def get_thesis(thesis_id: UUID) -> ThesisDTO:
        thesis = state.thesis_repository.get(thesis_id)
        if thesis is None:
            raise HTTPException(status_code=404, detail="Thesis not found")
        return ThesisDTO(
            id=thesis.id,
            portfolio_id=thesis.portfolio_id,
            status=thesis.status,
            current_version=thesis.current_version,
        )

    @router.get("/theses/{thesis_id}/outcomes", response_model=dict[str, str])
    def get_thesis_outcomes(thesis_id: UUID) -> dict[str, str]:
        thesis = state.thesis_repository.get(thesis_id)
        if thesis is None:
            raise HTTPException(status_code=404, detail="Thesis not found")
        return {"status": thesis.status.value}

    @router.post("/meetings", response_model=MeetingDTO)
    async def create_meeting(request: CreateMeetingRequest) -> MeetingDTO:
        meeting = state.meeting_service.create_meeting(
            constitution_id=request.constitution_id,
            portfolio_id=request.portfolio_id,
            meeting_type=request.meeting_type,
            trigger_type=request.trigger_type,
            participant_ids=request.participant_ids,
        )
        started = state.meeting_service.start_meeting(meeting)
        await state.websocket_manager.broadcast(
            WebSocketEvent(
                topic="ws.meeting_message",
                event_name=ApiEventName.MEETING_STARTED.value,
                payload={"meeting_id": str(started.id)},
            )
        )
        return MeetingDTO(
            id=started.id,
            constitution_id=started.constitution_id,
            portfolio_id=started.portfolio_id,
            meeting_type=started.meeting_type,
            trigger_type=started.trigger_type,
            status=started.status.value,
            started_at=started.started_at,
            ended_at=started.ended_at,
        )

    @router.get("/meetings", response_model=list[MeetingDTO])
    def list_meetings() -> list[MeetingDTO]:
        return [
            MeetingDTO(
                id=meeting.id,
                constitution_id=meeting.constitution_id,
                portfolio_id=meeting.portfolio_id,
                meeting_type=meeting.meeting_type,
                trigger_type=meeting.trigger_type,
                status=meeting.status.value,
                started_at=meeting.started_at,
                ended_at=meeting.ended_at,
            )
            for meeting in state.meeting_repository.list_all()
        ]

    @router.get("/meetings/{meeting_id}", response_model=MeetingDTO)
    def get_meeting(meeting_id: UUID) -> MeetingDTO:
        meeting = state.meeting_repository.get(meeting_id)
        if meeting is None:
            raise HTTPException(status_code=404, detail="Meeting not found")
        return MeetingDTO(
            id=meeting.id,
            constitution_id=meeting.constitution_id,
            portfolio_id=meeting.portfolio_id,
            meeting_type=meeting.meeting_type,
            trigger_type=meeting.trigger_type,
            status=meeting.status.value,
            started_at=meeting.started_at,
            ended_at=meeting.ended_at,
        )

    @router.get("/meetings/{meeting_id}/history", response_model=list[MeetingHistoryEntry])
    def get_meeting_history(meeting_id: UUID) -> list[MeetingHistoryEntry]:
        messages = state.message_repository.list_for_meeting(meeting_id)
        votes = state.vote_repository.list_for_meeting(meeting_id)
        decisions = state.decision_repository.list_for_meeting(meeting_id)

        history: list[MeetingHistoryEntry] = [
            MeetingHistoryEntry(
                entry_type="message",
                agent_id=message.agent_id,
                content=message.content,
                message_type=message.message_type.value,
            )
            for message in messages
        ]
        history.extend(
            MeetingHistoryEntry(
                entry_type="vote",
                agent_id=vote.agent_id,
                vote=vote.vote,
                confidence=vote.confidence,
            )
            for vote in votes
        )
        history.extend(
            MeetingHistoryEntry(
                entry_type="decision",
                decision_type=decision.action,
                confidence=decision.confidence,
                rationale=decision.rationale,
            )
            for decision in decisions
        )
        return history

    @router.get("/meetings/{meeting_id}/summary", response_model=dict[str, str])
    def get_meeting_summary(meeting_id: UUID) -> dict[str, str]:
        meeting = state.meeting_repository.get(meeting_id)
        if meeting is None:
            raise HTTPException(status_code=404, detail="Meeting not found")
        return {"meeting_id": str(meeting.id), "status": meeting.status.value}

    @router.post("/meetings/{meeting_id}/votes", response_model=VoteDTO)
    async def cast_vote(meeting_id: UUID, request: CastVoteRequest) -> VoteDTO:
        vote = state.vote_service.cast_vote(
            meeting_id=meeting_id,
            agent_id=request.agent_id,
            vote=request.vote,
            confidence=request.confidence,
        )
        await state.websocket_manager.broadcast(
            WebSocketEvent(
                topic="ws.vote_update",
                event_name=ApiEventName.VOTE_UPDATED.value,
                payload={
                    "meeting_id": str(vote.meeting_id),
                    "agent_id": str(vote.agent_id),
                    "vote": vote.vote.value,
                    "confidence": vote.confidence,
                },
            )
        )
        return VoteDTO(
            meeting_id=vote.meeting_id,
            agent_id=vote.agent_id,
            vote=vote.vote,
            confidence=vote.confidence,
        )

    @router.post("/meetings/{meeting_id}/decision", response_model=DecisionDTO)
    async def request_portfolio_manager_decision(
        meeting_id: UUID,
        request: RequestDecisionPayload,
    ) -> DecisionDTO:
        meeting = state.meeting_repository.get(meeting_id)
        if meeting is None:
            raise HTTPException(status_code=404, detail="Meeting not found")
        thesis = state.thesis_repository.get(request.thesis_id)
        if thesis is None:
            raise HTTPException(status_code=404, detail="Thesis not found")

        decision = state.decision_service.create_final_decision(
            meeting=meeting,
            thesis=thesis,
            actor_role=request.actor_role,
            decision_type=request.decision_type,
            confidence=request.confidence,
            rationale=request.rationale,
            position_size=request.position_size,
        )

        updated_thesis = state.thesis_repository.get(thesis.id)
        if updated_thesis is None:
            raise HTTPException(status_code=500, detail="Updated thesis missing")

        await state.websocket_manager.broadcast(
            WebSocketEvent(
                topic="ws.meeting_complete",
                event_name=ApiEventName.DECISION_CREATED.value,
                payload={
                    "meeting_id": str(meeting_id),
                    "decision_type": decision.action.value,
                    "resulting_thesis_status": updated_thesis.status.value,
                },
            )
        )
        return DecisionDTO(
            meeting_id=decision.meeting_id,
            decision_type=decision.action,
            confidence=decision.confidence,
            position_size=decision.position_size,
            rationale=decision.rationale,
            trade_action=None,
            resulting_thesis_status=updated_thesis.status,
        )

    @router.websocket("/ws")
    async def websocket_endpoint(websocket: WebSocket) -> None:
        await state.websocket_manager.connect(websocket)
        try:
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            state.websocket_manager.disconnect(websocket)

    return router
