from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Dict, Any
from app.memory.memory_store import MemoryStore


@dataclass(frozen=True)
class MemoryAccessDecision:
    allowed: bool
    requires_governance_approval: bool
    message: str


class MemoryIsolationGate:
    def __init__(self, store: MemoryStore):
        self.store = store

    def check_access(
        self,
        requesting_tenant_id: Optional[str],
        target_record: Optional[Dict[str, Any]],
        is_write: bool,
    ) -> MemoryAccessDecision:
        """
        Core isolation enforcement:
        - session: temporary per‑task
        - tenant_private: belongs only to its tenant
        - global_shared: read‑only normally; writes require governance approval
        """
        if target_record is None:
            return MemoryAccessDecision(
                allowed=True,
                requires_governance_approval=False,
                message="new_memory",
            )

        zone = target_record["memory_zone"]
        owner_tenant = target_record["tenant_id"]

        if zone == "tenant_private":
            if owner_tenant != requesting_tenant_id:
                return MemoryAccessDecision(
                    allowed=False,
                    requires_governance_approval=False,
                    message="tenant_private_memory_isolated",
                )
            return MemoryAccessDecision(
                allowed=True,
                requires_governance_approval=False,
                message="allowed",
            )

        if zone == "global_shared":
            if is_write:
                return MemoryAccessDecision(
                    allowed=False,
                    requires_governance_approval=True,
                    message="global_shared_write_requires_approval",
                )
            return MemoryAccessDecision(
                allowed=True,
                requires_governance_approval=False,
                message="global_shared_read_allowed",
            )

        # session memory
        return MemoryAccessDecision(
            allowed=True,
            requires_governance_approval=False,
            message="session_memory",
        )
