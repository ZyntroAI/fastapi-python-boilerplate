from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, List, Optional


@dataclass(frozen=True)
class HumanIntervention:
    intervention_id: str
    reviewer_id: str
    feedback: str
    temporary_tool_permissions: List[str]
    created_at: str


@dataclass(frozen=True)
class InteractiveSession:
    task_id: str
    session_status: str  # running, paused, resumed, cancelled
    current_memory_snapshot: Dict[str, Any]
    pending_sandbox_preview: Optional[Dict[str, Any]]
    interventions: List[HumanIntervention]
