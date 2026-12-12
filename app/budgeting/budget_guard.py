from __future__ import annotations
from dataclasses import dataclass
from app.budgeting.budget_definition import Budget
from app.budgeting.spend_tracker import SpendTracker


@dataclass(frozen=True)
class BudgetDecision:
    allowed: bool
    alert: bool
    message: str


class BudgetGuard:
    def __init__(self, tracker: SpendTracker):
        self.tracker = tracker

    def check(
        self,
        budget: Budget,
        estimated_task_cost_usd: float,
    ) -> BudgetDecision:
        current_total = self.tracker.get_total(budget.tenant_id)
        projected = current_total + estimated_task_cost_usd

        if estimated_task_cost_usd > budget.per_task_max_usd:
            return BudgetDecision(
                allowed=False,
                alert=True,
                message="per_task_budget_exceeded",
            )

        if projected > budget.monthly_hard_limit_usd:
            return BudgetDecision(
                allowed=False,
                alert=True,
                message="monthly_hard_limit_exceeded",
            )

        if projected > budget.monthly_soft_limit_usd:
            return BudgetDecision(
                allowed=True,
                alert=True,
                message="approaching_monthly_limit",
            )

        return BudgetDecision(
            allowed=True,
            alert=False,
            message="within_budget",
        )
