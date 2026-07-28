from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID, uuid4

from fintra_backend.db.models import (
    MeetingDecisionModel,
    MeetingModel,
    MeetingVoteModel,
    ReportModel,
    ReportVersionModel,
)
from fintra_backend.db.repositories import ReportRepository


@dataclass(slots=True)
class ReportService:
    report_repository: ReportRepository

    def create_report(self, meeting_id: UUID) -> ReportModel:
        existing = self.report_repository.get_for_meeting(meeting_id)
        if existing is not None:
            return existing
        return self.report_repository.create(
            ReportModel(id=uuid4(), meeting_id=meeting_id, current_version=0)
        )

    def add_version(
        self,
        *,
        report: ReportModel,
        markdown_content: str,
        json_content: dict[str, object],
    ) -> ReportVersionModel:
        next_version = report.current_version + 1
        version = self.report_repository.add_version(
            ReportVersionModel(
                id=uuid4(),
                report_id=report.id,
                version_number=next_version,
                markdown_content=markdown_content,
                json_content=json_content,
            )
        )
        report.current_version = next_version
        self.report_repository.update(report)
        return version

    def generate_meeting_report(
        self,
        *,
        meeting: MeetingModel,
        votes: list[MeetingVoteModel],
        decision: MeetingDecisionModel,
    ) -> ReportVersionModel:
        report = self.create_report(meeting.id)
        markdown_content = self._render_markdown(meeting, votes, decision)
        json_content = self._render_json(meeting, votes, decision)
        return self.add_version(
            report=report,
            markdown_content=markdown_content,
            json_content=json_content,
        )

    @staticmethod
    def _render_markdown(
        meeting: MeetingModel,
        votes: list[MeetingVoteModel],
        decision: MeetingDecisionModel,
    ) -> str:
        vote_lines = "\n".join(
            f"- Agent `{vote.agent_id}` voted **{vote.vote.value}** "
            f"(confidence {vote.confidence})"
            for vote in votes
        )
        if not vote_lines:
            vote_lines = "- No advisory votes recorded."
        return (
            f"# Meeting Report\n\n"
            f"Meeting: `{meeting.id}`\n\n"
            f"Type: {meeting.meeting_type}\n\n"
            f"Status: {meeting.status.value}\n\n"
            f"## Advisory Votes\n\n"
            f"{vote_lines}\n\n"
            f"## Final Decision\n\n"
            f"- Decision: **{decision.action.value}**\n"
            f"- Confidence: {decision.confidence}\n"
            f"- Rationale: {decision.rationale}\n"
        )

    @staticmethod
    def _render_json(
        meeting: MeetingModel,
        votes: list[MeetingVoteModel],
        decision: MeetingDecisionModel,
    ) -> dict[str, object]:
        return {
            "meeting_id": str(meeting.id),
            "meeting_type": meeting.meeting_type,
            "status": meeting.status.value,
            "votes": [
                {
                    "agent_id": str(vote.agent_id),
                    "vote": vote.vote.value,
                    "confidence": vote.confidence,
                }
                for vote in votes
            ],
            "decision": {
                "decision_type": decision.action.value,
                "confidence": decision.confidence,
                "rationale": decision.rationale,
                "position_size": (
                    str(decision.position_size)
                    if decision.position_size is not None
                    else None
                ),
            },
        }
