from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, Optional


@dataclass(frozen=True)
class MemoryRecord:
    memory_id: str
    tenant_id: Optional[str]
    memory_zone: str  # "session", "tenant_private", "global_shared"
    key: str
    value: Dict[str, Any]
    created_at: str
    updated_at: str
