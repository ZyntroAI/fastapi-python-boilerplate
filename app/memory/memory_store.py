from __future__ import annotations
import uuid
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List


def utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


class MemoryStore:
    def __init__(self):
        self.records: Dict[str, Dict[str, Any]] = {}

    def write(
        self,
        memory_id: str,
        tenant_id: Optional[str],
        memory_zone: str,
        key: str,
        value: Dict[str, Any],
    ):
        now = utc_iso()
        self.records[memory_id] = {
            "memory_id": memory_id,
            "tenant_id": tenant_id,
            "memory_zone": memory_zone,
            "key": key,
            "value": value,
            "created_at": now,
            "updated_at": now,
        }

    def read(self, memory_id: str) -> Optional[Dict[str, Any]]:
        return self.records.get(memory_id)

    def list_by_tenant_and_zone(self, tenant_id: str, memory_zone: str) -> List[Dict[str, Any]]:
        return [
            rec
            for rec in self.records.values()
            if rec["tenant_id"] == tenant_id and rec["memory_zone"] == memory_zone
        ]
