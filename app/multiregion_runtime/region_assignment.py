from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class TenantRegionAssignment:
    tenant_id: str
    primary_region: str
    permitted_regions: list[str]
