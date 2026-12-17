import asyncio
import uuid
from app.agents.base import AgentTask
from app.agents.registry import AgentRegistry
from app.orchestrator.dependency_graph import DependencyGraph
from app.orchestrator.scheduler import TaskScheduler
from app.runtime.journal import ExecutionJournal
from app.evaluation.quality_gate import evaluate_agent_result

class Orchestrator:
    def __init__(self, registry: AgentRegistry, max_concurrency: int = 4):
        self.registry = registry
        self.scheduler = TaskScheduler(max_concurrency)
        self.journal = ExecutionJournal()

    async def execute_plan(self, plan: list[dict]) -> dict:
        run_id = str(uuid.uuid4())
        graph = DependencyGraph()
        task_map: dict[str, AgentTask] = {}

        # Build DAG
        for item in plan:
            task = AgentTask(
                task_id=item["task_id"],
                run_id=run_id,
                agent_id=item["agent_id"],
                instruction=item["instruction"],
                dependencies=item.get("dependencies", []),
            )
            task_map[task.task_id] = task
            graph.add_task(task.task_id, task.dependencies)

        graph.validate()
        self.journal.append(run_id, "system", "plan_validated", {"tasks": list(task_map.keys())})

        completed: set[str] = set()
        submitted: set[str] = set()
        results: dict[str, dict] = {}

        # Execution loop
        while len(completed) < len(task_map):
            ready = graph.ready_tasks(completed, submitted)
            if not ready:
                break  # Blocked or cycle

            for tid in ready:
                submitted.add(tid)
                self.journal.append(run_id, tid, "task_submitted", {})

            async def execute_one(task_id: str):
                task = task_map[task_id]
                agent_def = self.registry.get(task.agent_id)
                try:
                    result = await asyncio.wait_for(
                        agent_def.agent.execute(task),
                        timeout=task.timeout_seconds
                    )
                    results[task_id] = result.model_dump()
                    self.journal.append(run_id, task_id, f"task_{result.status}", result.model_dump())

                    # Quality gate
                    eval_result = evaluate_agent_result(results[task_id])
                    if eval_result.passed and result.status == "succeeded":
                        completed.add(task_id)
                    return result
                except asyncio.TimeoutError:
                    results[task_id] = {"status": "failed", "error": "timeout"}
                    self.journal.append(run
