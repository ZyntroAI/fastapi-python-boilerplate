"""
Checkpoint Manager (In-memory for dev/single-worker)
- Save/Resume conversation state with bounded memory
- Per-Session Isolation
Replace MemorySaver / SessionManager with Redis or PostgreSQL in production.
"""
from __future__ import annotations

from collections import OrderedDict
from datetime import datetime, timezone
from typing import Any

from langgraph.checkpoint.memory import MemorySaver

checkpointer = MemorySaver()


class SessionManager:
    def __init__(self, max_sessions: int = 1000, max_history: int = 50) -> None:
        self._max_sessions = max_sessions
        self._max_history = max_history
        self.sessions: OrderedDict[str, dict[str, Any]] = OrderedDict()

    def create_session(
        self,
        session_id: str,
        metadata: dict[str, Any] | None = None,
        *,
        overwrite: bool = False,
    ) -> dict[str, Any]:
        """Register a new session (or return existing unless overwrite=True)."""
        if session_id in self.sessions and not overwrite:
            self.sessions.move_to_end(session_id)
            return self.sessions[session_id]

        while len(self.sessions) >= self._max_sessions:
            self.sessions.popitem(last=False)

        self.sessions[session_id] = {
            "created_at": datetime.now(timezone.utc).isoformat(),
            "messages": [],
            "context_guard_history": [],
            "metadata": dict(metadata) if metadata else {},
            "checkpoint_available": False,
        }
        return self.sessions[session_id]

    def get_session(self, session_id: str) -> dict[str, Any] | None:
        """Retrieve session and mark as recently used."""
        session = self.sessions.get(session_id)
        if session is not None:
            self.sessions.move_to_end(session_id)
        return session

    def save_to_session(
        self,
        session_id: str,
        messages: list[Any],
        guard_metrics: dict[str, Any],
    ) -> None:
        """Save progress and bounded guard metrics."""
        session = self.get_session(session_id) or self.create_session(session_id)
        session["messages"] = list(messages)
        history = session["context_guard_history"]
        history.append(
            {
                **guard_metrics,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )
        if len(history) > self._max_history:
            del history[: len(history) - self._max_history]
        session["checkpoint_available"] = True

    def resume_session(self, session_id: str) -> list[Any] | None:
        """Restore a copy of messages from the last checkpoint."""
        session = self.get_session(session_id)
        if not session or not session["checkpoint_available"]:
            return None
        return list(session["messages"])

    def delete_session(self, session_id: str) -> None:
        """Remove a session from memory."""
        self.sessions.pop(session_id, None)


session_manager = SessionManager()
