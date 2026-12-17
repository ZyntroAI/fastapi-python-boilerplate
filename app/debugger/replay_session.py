from __future__ import annotations
import uuid
from dataclasses import dataclass
from typing import List, Dict, Any, Optional


@dataclass(frozen=True)
class ReplayFrame:
    frame_index: int
    event_type: str
    event_payload: Dict[str, Any]
    memory_snapshot: Dict[str, Any]
    gateway_decision: Optional[Dict[str, Any]]


@dataclass(frozen=True)
class ReplaySession:
    session_id: str
    task_id: str
    frames: List[ReplayFrame]
    current_frame_index: int


def create_replay_session(task_id: str, frames: List[ReplayFrame]) -> ReplaySession:
    return ReplaySession(
        session_id=str(uuid.uuid4()),
        task_id=task_id,
        frames=frames,
        current_frame_index=0,
    )
