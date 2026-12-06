import asyncio
from dataclasses import dataclass
import logging
import uuid

from app.core.request_trace import get_optional_request_id

logger = logging.getLogger(__name__)

@dataclass(frozen=True)
class TaskTraceRecord:
    job_name: str
    task_correlation_id: str
    parent_request_id: str | None
    active_request_id_during_task: str | None

async def run_traced_background_job(
    *,
    job_name: str,
    parent_request_id: str | None,
    recorded_traces: list[TaskTraceRecord],
    delay: float = 0.01,
) -> None:
    task_correlation_id = f"job-{uuid.uuid4().hex[:12]}"
    await asyncio.sleep(delay)
    active_req_id = get_optional_request_id()
    logger.info(
        "Background job finished job=%s task_correlation_id=%s parent_request_id=%s active_ctx_request_id=%s",
        job_name, task_correlation_id, parent_request_id or "none", active_req_id or "none",
    )
    recorded_traces.append(TaskTraceRecord(
        job_name=job_name,
        task_correlation_id=task_correlation_id,
        parent_request_id=parent_request_id,
        active_request_id_during_task=active_req_id,
    ))
