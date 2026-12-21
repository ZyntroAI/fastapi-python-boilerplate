
## 📄 `app/workflow_optimizer/optimization_candidate.py`
```python
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any


@dataclass(frozen=True)
class WorkflowOptimizationCandidate:
    candidate_id: str
    workflow_id: str
    suggested_modification: Dict[str, Any]
    projected_duration_saving_ms: int
    projected_cost_saving_usd: float
    projected_reliability_improvement: float
