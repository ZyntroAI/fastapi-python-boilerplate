from app.workflow_optimizer.execution_trace import WorkflowExecutionTrace
from app.workflow_optimizer.workflow_optimizer import WorkflowOptimizer


def test_optimizer_produces_candidate():
    traces = [
        WorkflowExecutionTrace(
            trace_id="tr‑001",
            workflow_id="wf‑code‑review",
            executed_step_ids=["s1", "s2", "s3"],
            total_duration_ms=7200,
            estimated_cost_usd=0.45,
            failure_count=0,
        )
    ]
    optimizer = WorkflowOptimizer()
    candidate = optimizer.suggest_optimization("wf‑code‑review", traces)
    assert candidate is not None
    assert candidate.projected_duration_saving_ms > 0
