from app.agents.base import AgentTask, AgentResult

class KnowledgeAgent:
    async def execute(self, task: AgentTask) -> AgentResult:
        return AgentResult(
            task_id=task.task_id,
            agent_id=task.agent_id,
            status="pending_review",
            output={"note": "Stillworks/MCP adapter — connect via MCP Gateway in v1.3"},
            trace_id=task.run_id
        )
