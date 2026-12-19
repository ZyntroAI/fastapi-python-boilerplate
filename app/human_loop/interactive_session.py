from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

SessionStatus = Literal["running", "paused", "resumed", "cancelled"]


@dataclass(frozen=True)
class HumanIntervention:
    intervention_id: str
    reviewer_id: str
    feedback: str
    temporary_tool_permissions: tuple[str, ...]
    created_at: str


@dataclass(frozen=True)
class InteractiveSession:
    task_id: str
    session_status: SessionStatus
    current_memory_snapshot: dict[str, Any] = field(default_factory=dict)
    pending_sandbox_preview: dict[str, Any] | None = None
    interventions: tuple[HumanIntervention, ...] = ()
