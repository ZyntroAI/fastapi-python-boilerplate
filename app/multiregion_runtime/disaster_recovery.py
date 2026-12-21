from __future__ import annotations
from dataclasses import dataclass
from app.multiregion_runtime.region_assignment import TenantRegionAssignment


@dataclass(frozen=True)
class FailoverCandidate:
    tenant_id: str
    from_region: str
    to_region: str


class DisasterRecoveryManager:
    def propose_failover(
        self,
        assignment: TenantRegionAssignment,
    ) -> FailoverCandidate | None:
        if len(assignment.permitted_regions) < 2:
            return None
        backup = next(r for r in assignment.permitted_regions if r != assignment.primary_region)
        return FailoverCandidate(
            tenant_id=assignment.tenant_id,
            from_region=assignment.primary_region,
            to_region=backup,
        )
