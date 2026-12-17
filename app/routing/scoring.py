
## 📄 `app/routing/scoring.py`
```python
from __future__ import annotations
from dataclasses import dataclass
from app.routing.provider_profile import ProviderProfile


@dataclass(frozen=True)
class RouteScore:
    composite_score: float
    success_component: float
    quality_component: float
    latency_component: float
    cost_component: float


def calculate_route_score(profile: ProviderProfile) -> RouteScore:
    """
    Weighted composite score used to select the best available provider.
    Higher composite score = better provider for this task type.
    """
    success = profile.success_rate * 0.40
    quality = profile.semantic_quality_avg * 0.35
    latency = max(0, 1.0 - (profile.avg_latency_ms / 30000.0)) * 0.15
    cost = max(0, 1.0 - (profile.estimated_cost_per_task_usd / 10.0)) * 0.10

    composite = success + quality + latency + cost

    return RouteScore(
        composite_score=composite,
        success_component=success,
        quality_component=quality,
        latency_component=latency,
        cost_component=cost,
    )
