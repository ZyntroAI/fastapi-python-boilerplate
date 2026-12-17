from __future__ import annotations
from typing import List, Optional
from app.prompt_refine.prompt_candidate import PromptTestResult


class PromptRecommender:
    def select_best(
        self,
        results: List[PromptTestResult],
    ) -> Optional[PromptTestResult]:
        if not results:
            return None
        return max(results, key=lambda r: r.average_quality_score)
