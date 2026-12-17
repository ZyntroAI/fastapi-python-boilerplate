from __future__ import annotations
import uuid
from typing import Dict, Optional
from app.quarantine.quarantine_record import QuarantineRecord


class QuarantineStore:
    def __init__(self):
        self.records: Dict[str, QuarantineRecord] = {}

    def create(
        self,
        task_id: str,
        tenant_id: str,
        reason: str,
        evidence_snapshot: Dict[str, Any],
    ) -> str:
        quarantine_id = str(uuid.uuid4())
        self.records[quarantine_id] = QuarantineRecord(
            quarantine_id=quarantine_id,
            task_id=task_id,
            tenant_id=tenant_id,
            reason=reason,
            evidence_snapshot=evidence_snapshot,
            status="quarantined",
            investigator_notes=None,
        )
        return quarantine_id

    def update_status(self, quarantine_id: str, new_status: str, notes: Optional[str]):
        rec = self.records.get(quarantine_id)
        if rec is None:
            return
        self.records[quarantine_id] = QuarantineRecord(
            quarantine_id=rec.quarantine_id,
            task_id=rec.task_id,
            tenant_id=rec.tenant_id,
            reason=rec.reason,
            evidence_snapshot=rec.evidence_snapshot,
            status=new_status,
            investigator_notes=notes,
        )

    def get_by_task(self, task_id: str) -> Optional[QuarantineRecord]:
        for rec in self.records.values():
            if rec.task_id == task_id:
                return rec
        return None
