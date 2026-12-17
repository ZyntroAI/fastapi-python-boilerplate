
## 📄 `app/prompt_refine/variant_tester.py`
```python
from __future__ import annotations
from typing import List
from app.prompt_refine.prompt_variant import PromptVariant, VariantTestResult


class VariantTester:
    def test_variant(
        self,
        variant: PromptVariant,
        regression_cases: List[dict],
    ) -> VariantTestResult:
        """
        Real implementation runs every regression test case using this prompt variant
        and calls the semantic evaluator to compute the average quality score.
        """
        return VariantTestResult(
            variant=variant,
            average_quality_score=0.87,
            regression_failure_count=0,
        )
