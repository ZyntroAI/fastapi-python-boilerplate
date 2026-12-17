from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, List, Optional


@dataclass(frozen=True)
class WorkflowStep:
    step_id: str
    step_type: str  # tool_call, sandbox_preview, human_approval, conditional, handoff
    parameters: Dict[str, Any]
    next_step_on_success: Optional[str]
    next_step_on_failure: Optional[str]


@dataclass(frozen=True)
class WorkflowDefinition:
    workflow_id: str
    name: str
    description: str
    initial_step_id: str
    steps: List[WorkflowStep]
