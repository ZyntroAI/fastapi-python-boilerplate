from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, List


@dataclass(frozen=True)
class EvidenceBundle:
    bundle_id: str
    task_id: str
    event_journal: List[Dict[str, Any]]
    memory_snapshots: List[Dict[str, Any]]
    sandbox_previews: List[Dict[str, Any]]
    human_interventions: List[Dict[str, Any]]
    approval_records: List[Dict[str, Any]]
    semantic_reports: List[Dict[str, Any]]
    created_at: str
