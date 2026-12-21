
## 📄 `tests/test_self_improving.py`
```python
from app.self_improving.autonomous_generator import AutonomousImprovementGenerator
from app.self_improving.promotion_gate import AutonomousPromotionGate
from app.workflow_optimizer.execution_trace import WorkflowExecutionTrace


def test_generator_produces_candidate():
    traces = [
        WorkflowExecutionTrace(
            trace_id="tr‑001",
            workflow_id="wf‑code‑review",
            executed_step_ids=["s1", "s2"],
            total_duration_ms=6000,
            estimated_cost_usd=0.35,
            failure_count=0,
        )
    ]
    generator = AutonomousImprovementGenerator()
    candidates = generator.generate_candidates(traces)
    assert len(candidates) > 0


def test_promotion_gate():
    generator = AutonomousImprovementGenerator()
    gate = AutonomousPromotionGate()
    traces = [WorkflowExecutionTrace("tr‑001", "wf‑demo", ["s1"], 4000, 0.20, 0)]
    candidates = generator.generate_candidates(traces)
    result = gate.evaluate(candidates[0])
    assert result.safe
