from __future__ import annotations
import uuid
from datetime import datetime, timezone
from typing import Dict, Optional
from app.evidence.evidence_bundle import EvidenceBundle
from app.evidence.signer import sign_bundle


def utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


@dataclass(frozen=True)
class StoredExport:
    export_id: str
    signed: SignedEvidence
    created_at: str


class EvidenceExportStore:
    def __init__(self):
        self.exports: Dict[str, StoredExport] = {}

    def export(self, bundle: EvidenceBundle) -> str:
        export_id = str(uuid.uuid4())
        as_dict = {
            "bundle_id": bundle.bundle_id,
            "task_id": bundle.task_id,
            "event_journal": bundle.event_journal,
            "memory_snapshots": bundle.memory_snapshots,
            "sandbox_previews": bundle.sandbox_previews,
            "human_interventions": bundle.human_interventions,
            "approval_records": bundle.approval_records,
            "semantic_reports": bundle.semantic_reports,
            "created_at": bundle.created_at,
        }
        signed = sign_bundle(as_dict)
        self.exports[export_id] = StoredExport(
            export_id=export_id,
            signed=signed,
            created_at=utc_iso(),
        )
        return export_id

    def get(self, export_id: str) -> Optional[StoredExport]:
        return self.exports.get(export_id)
