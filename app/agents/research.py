from app.agents.base import AgentTask, AgentResult
from app.providers.manus import ManusClient

class ResearchAgent:
    def __init__(self, manus_client: ManusClient):
        self.client = manus_client

    async def execute(self, task: AgentTask) -> AgentResult:
        try:
            resp = await self.client.create_task(
                prompt=task.instruction,
                title=f"Research:{task.task_id}"
            )
            return AgentResult(
                task_id=task.task_id,
                agent_id=task.agent_id,
                status="submitted",
                output={"provider_task_id": resp.get("task_id"), "provider": "manus"},
                trace_id=task.run_id
            )
        except Exception as e:
            return AgentResult(
                task_id=task.task_id,
                agent_id=task.agent_id,
                status="failed",
                error=str(e),
                trace_id=task.run_id
            )
