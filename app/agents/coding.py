from app.agents.base import AgentTask, AgentResult

class CodingAgent:
    async def execute(self, task: AgentTask) -> AgentResult:
        return AgentResult(
            task_id=task.task_id,
            agent_id=task.agent_id,
            status="pending_review",
            output={"note": "Local coding provider — implement your LLM adapter here"},
            trace_id=task.run_id
        )
