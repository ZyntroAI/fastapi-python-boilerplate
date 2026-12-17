
## 📄 `app/workflow_builder/workflow_validator.py`
```python
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Optional
from app.workflow_builder.workflow_definition import WorkflowDefinition, WorkflowStep


@dataclass(frozen=True)
class WorkflowValidationResult:
    valid: bool
    message: str


class WorkflowValidator:
    def validate(self, workflow: WorkflowDefinition) -> WorkflowValidationResult:
        step_map: Dict[str, WorkflowStep] = {s.step_id: s for s in workflow.steps}

        if workflow.initial_step_id not in step_map:
            return WorkflowValidationResult(
                valid=False,
                message="initial_step_id references a non‑existent step",
            )

        for step in workflow.steps:
            if step.next_step_on_success and step.next_step_on_success not in step_map:
                return WorkflowValidationResult(
                    valid=False,
                    message=f"success branch references missing step {step.next_step_on_success}",
                )
            if step.next_step_on_failure and step.next_step_on_failure not in step_map:
                return WorkflowValidationResult(
                    valid=False,
                    message=f"failure branch references missing step {step.next_step_on_failure}",
                )

        return WorkflowValidationResult(
            valid=True,
            message="workflow_definition_valid",
        )
