import asyncio

from fastapi import APIRouter, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.background_db_retry import DbRetryAttemptRecord, run_db_retryable_job
from app.core.request_trace import get_optional_request_id

router = APIRouter(prefix="/api/v1/jobs", tags=["jobs"])

class ScheduleJobResponse(BaseModel):
    status: str
    parent_request_id: str | None
    task_correlation_id: str | None = None

def create_job_router(
    *,
    active_tasks: set[asyncio.Task[None]],
    recorded_attempts: list[DbRetryAttemptRecord],
    session_factory: async_sessionmaker[AsyncSession],
) -> APIRouter:
    @router.post("/schedule", status_code=status.HTTP_202_ACCEPTED)
    async def schedule_job(
        job_name: str, fail_until_attempt: int = 1, max_attempts: int = 3,
    ) -> ScheduleJobResponse:
        parent_req_id: str | None = get_optional_request_id()
        task: asyncio.Task[None] = asyncio.create_task(run_db_retryable_job(
            session_factory=session_factory,
            job_name=job_name,
            fail_until_attempt=fail_until_attempt,
            max_attempts=max_attempts,
            parent_request_id=parent_req_id,
            recorded_attempts=recorded_attempts,
        ))
        active_tasks.add(task)
        task.add_done_callback(active_tasks.discard)
        return ScheduleJobResponse(status="accepted", parent_request_id=parent_req_id)

    return router
