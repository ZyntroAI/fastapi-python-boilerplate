from app.workflow_builder.workflow_definition import WorkflowDefinition, WorkflowStep
from app.workflow_builder.workflow_validator import WorkflowValidator
from app.workflow_builder.workflow_executor import WorkflowExecutor


def test_valid_workflow():
    workflow = WorkflowDefinition(
        workflow_id="wf‑001",
        name="Code Review Workflow",
        description="Research → Draft → Human Approval → Commit",
        initial_step_id="step‑research",
        steps=[
            WorkflowStep("step‑research", "tool_call", {}, "step‑draft", None),
            WorkflowStep("step‑draft", "tool_call", {}, "step‑approval", None),
            WorkflowStep("step‑approval", "human_approval", {}, "step‑commit", None),
            WorkflowStep("step‑commit", "tool_call", {}, None, None),
        ],
    )
    validator = WorkflowValidator()
    result = validator.validate(workflow)
    assert result.valid


def test_workflow_execution_advances():
    workflow = WorkflowDefinition(
        workflow_id="wf‑002",
        name="Simple",
        description="",
        initial_step_id="s1",
        steps=[
            WorkflowStep("s1", "tool_call", {}, "s2", None),
            WorkflowStep("s2", "tool_call", {}, None, None),
        ],
    )
    executor = WorkflowExecutor(workflow)
    running = executor.start()
    advanced = executor.advance(running.current_step_id, success=True)
    assert advanced.current_step_id == "s2"
