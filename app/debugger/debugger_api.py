from __future__ import annotations
from typing import Dict, Any, List
from app.debugger.replay_session import ReplaySession, create_replay_session
from app.debugger.step_engine import StepEngine


class DebuggerSessionStore:
    def __init__(self):
        self.sessions: Dict[str, ReplaySession] = {}

    def start(self, task_id: str, frames: List[Dict[str, Any]]) -> str:
        session = create_replay_session(task_id, frames)
        self.sessions[session.session_id] = session
        return session.session_id

    def get_engine(self, session_id: str) -> StepEngine | None:
        session = self.sessions.get(session_id)
        if session is None:
            return None
        return StepEngine(session)
