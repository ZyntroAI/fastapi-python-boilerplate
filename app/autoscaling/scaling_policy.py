## 📄`app/autoscaling/scaling_policy.py`
```python
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class ScalingPolicy:
    min_workers: int
    max_workers: int
    scale_up_queue_threshold: int
    scale_down_queue_threshold: int
@dataclass(frozen=True)
class ScalingDecision:
target_worker_count: int
action: str  # scale_up, scale_down, no_change
