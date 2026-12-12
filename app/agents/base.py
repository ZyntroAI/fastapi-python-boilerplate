from typing import Any, Protocol
from pydantic import BaseModel, Field

class AgentTask(BaseModel):
    task_id: str
    run_id: str
    agent_id: str
    instruction: str
    input_data: dict[str, Any] = Field(default_factory=dict)
    dependencies: list[str] = Field(default_factory=list)
    timeout_seconds: int = 300

class AgentResult(BaseModel):
    task_id: str
    agent_id: str
    status: str  # submitted / running / succeeded / failed / pending_review
    output: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    trace_id: str

class Agent(Protocol):
    async def execute(self, task: AgentTask) -> AgentResult:
        ...
