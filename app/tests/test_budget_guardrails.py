from app.budgeting.budget_definition import Budget, SpendRecord
from app.budgeting.spend_tracker import SpendTracker
from app.budgeting.budget_guard import BudgetGuard


def test_hard_limit_blocks_execution():
    tracker = SpendTracker()
    guard = BudgetGuard(tracker)
    budget = Budget(
        tenant_id="tenant-alpha",
        monthly_hard_limit_usd=10.0,
        monthly_soft_limit_usd=8.0,
        per_task_max_usd=5.0,
    )
    tracker.record_spend(SpendRecord("tenant-alpha", "task-001", 7.0, "now"))
    decision = guard.check(budget, estimated_task_cost_usd=4.0)
    assert not decision.allowed
    assert decision.alert


def test_soft_limit_triggers_alert():
    tracker = SpendTracker()
    guard = BudgetGuard(tracker)
    budget = Budget(
        tenant_id="tenant-beta",
        monthly_hard_limit_usd=10.0,
        monthly_soft_limit_usd=8.0,
        per_task_max_usd=5.0,
    )
    tracker.record_spend(SpendRecord("tenant-beta", "task-001", 7.0, "now"))
    decision = guard.check(budget, estimated_task_cost_usd=1.5)
    assert decision.allowed
    assert decision.alert
