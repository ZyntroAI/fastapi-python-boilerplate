from __future__ import annotations
from typing import List, Optional
from app.routing.provider_profile import ProviderProfile
from app.routing.scoring import calculate_route_score


class PredictiveRouter:
    def select_best_provider(
        self,
        task_type: str,
        profiles: List[ProviderProfile],
    ) -> Optional[ProviderProfile]:
        filtered = [p for p in profiles if p.task_type == task_type]
        if not filtered:
            return None

        scored = [(calculate_route_score(p), p) for p in filtered]
        scored.sort(key=lambda item: item[0].composite_score, reverse=True)
        return scored[0][1]
