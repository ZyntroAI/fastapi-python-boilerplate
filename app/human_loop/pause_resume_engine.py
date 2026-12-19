# app/human_loop/pause_resume_engine.py
from __future__ import annotations

from dataclasses import dataclass, replace

from app.human_loop.interactive_session import InteractiveSession, SessionStatus


@dataclass(frozen=True)
class PauseResumeResult:
    success: bool
    new_status: SessionStatus
    message: str
    session: InteractiveSession


class PauseResumeEngine:
    def pause(self, session: InteractiveSession) -> PauseResumeResult:
        if session.session_status not in ("running", "resumed"):
            return PauseResumeResult(
                success=False,
                new_status=session.session_status,
                message="can_only_pause_running_session",
                session=session,
            )
        updated = replace(session, session_status="paused")
        return PauseResumeResult(
            success=True,
            new_status="paused",
            message="task_paused_for_human_review",
            session=updated,
        )

    def resume(self, session: InteractiveSession) -> PauseResumeResult:
        if session.session_status != "paused":
            return PauseResumeResult(
                success=False,
                new_status=session.session_status,
                message="can_only_resume_paused_session",
                session=session,
            )
        updated = replace(session, session_status="resumed")
        return PauseResumeResult(
            success=True,
            new_status="resumed",
            message="task_resumed_after_human_intervention",
            session=updated,
        )

    def cancel(self, session: InteractiveSession) -> PauseResumeResult:
        if session.session_status == "cancelled":
            return PauseResumeResult(
                success=False,
                new_status=session.session_status,
                message="session_already_cancelled",
                session=session,
            )
        updated = replace(session, session_status="cancelled")
        return PauseResumeResult(
            success=True,
            new_status="cancelled",
            message="task_cancelled",
            session=updated,
        )
