from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
from app.workflow_builder.workflow_definition import WorkflowDefinition, WorkflowStep


@dataclass(frozen=True)
class WorkflowExecutionResult:
    current_step_id: str
    completed: bool
    failed: bool


class WorkflowExecutor:
    def __init__(self, workflow: WorkflowDefinition):
        self.workflow = workflow
        self.step_map = {s.step_id: s for s in workflow.steps}

    def start(self) -> WorkflowExecutionResult:
        return WorkflowExecutionResult(
            current_step_id=self.workflow.initial_step_id,
            completed=False,
            failed=False,
        )

    def advance(self, current_step_id: str, success: bool) -> WorkflowExecutionResult:
        step = self.step_map.get(current_step_id)
        if step is None:
            return WorkflowExecutionResult(current_step_id, completed=False, failed=True)

        next_id = step.next_step_on_success if success else step.next_step_on_failure
        if next_id is None:
            return WorkflowExecutionResult(current_step_id, completed=True, failed=False)

        return WorkflowExecutionResult(next_id, completed=False, failed=False)
