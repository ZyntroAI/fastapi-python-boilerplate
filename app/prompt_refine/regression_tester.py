
## 📄 `app/prompt_refine/regression_tester.py`
```python
from __future__ import annotations
from typing import List
from app.prompt_refine.prompt_candidate import PromptCandidate, PromptTestResult


class PromptRegressionTester:
    def test_candidate(
        self,
        candidate: PromptCandidate,
        baseline_score: float,
    ) -> PromptTestResult:
        """
        Real implementation would execute the candidate prompt against the regression suite
        and run semantic evaluation for each case.
        This is the local placeholder.
        """
        if candidate.refined_prompt != candidate.original_prompt:
            avg_quality = baseline_score + 0.08
        else:
            avg_quality = baseline_score

        return PromptTestResult(
            candidate_id=candidate.candidate_id,
            average_quality_score=avg_quality,
            passed_regression_cases=18,
            total_regression_cases=20,
        )
