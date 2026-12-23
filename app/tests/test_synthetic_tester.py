
## 📄 `tests/test_synthetic_tester.py`
```python
from app.synthetic_tester.case_generator import SyntheticCaseGenerator
from app.workflow_optimizer.execution_trace import WorkflowExecutionTrace


def test_generator_produces_synthetic_cases():
    traces = [
        WorkflowExecutionTrace(
            trace_id="tr‑001",
            workflow_id="wf‑demo",
            executed_step_ids=["s1"],
            total_duration_ms=4000,
            estimated_cost_usd=0.20,
            failure_count=0,
        )
    ]
    generator = SyntheticCaseGenerator()
    cases = generator.generate(traces)
    assert len(cases) > 0
