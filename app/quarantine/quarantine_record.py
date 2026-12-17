from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, List, Optional


@dataclass(frozen=True)
class QuarantineRecord:
    quarantine_id: str
    task_id: str
    tenant_id: str
    reason: str
    evidence_snapshot: Dict[str, Any]
    status: str  # quarantined, released, closed
    investigator_notes: Optional[str]
