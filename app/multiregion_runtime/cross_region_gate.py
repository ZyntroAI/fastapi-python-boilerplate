
## 📄 `app/multiregion_runtime/cross_region_gate.py`
```python
from __future__ import annotations
from dataclasses import dataclass
from app.multiregion_runtime.region_assignment import TenantRegionAssignment


@dataclass(frozen=True)
class CrossRegionDecision:
    allowed: bool
    message: str


class CrossRegionGate:
    def validate_task_routing(
        self,
        assignment: TenantRegionAssignment,
        target_region: str,
    ) -> CrossRegionDecision:
        if target_region in assignment.permitted_regions:
            return CrossRegionDecision(
                allowed=True,
                message="routing_to_permitted_region",
            )
        return CrossRegionDecision(
            allowed=False,
            message="task_cannot_be_routed_to_forbidden_region",
        )
