from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, List, Optional


@dataclass(frozen=True)
class HandoffPackage:
    task_id: str
    from_agent_id: str
    to_agent_id: str
    event_journal: List[Dict[str, Any]]
    memory_snapshot: Dict[str, Any]
    pending_approvals: List[Dict[str, Any]]
    sandbox_previews: List[Dict[str, Any]]
    handoff_notes: str
