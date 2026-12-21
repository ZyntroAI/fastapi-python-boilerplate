import asyncio
from dataclasses import dataclass
import logging
from typing import Literal
import uuid

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

logger = logging.getLogger(__name__)

def _sanitize_for_log(value: object) -> str:
    return str(value).replace("\r", "").replace("\n", "")

DbRetryStatus = Literal["rolled_back_and_retrying", "committed", "rolled_back_exhausted"]

@dataclass(frozen=True)
class DbRetryAttemptRecord:
    job_name: str
    task_correlation_id: str
    parent_request_id: str | None
    attempt_number: int
    status: DbRetryStatus
    rolled_back: bool
    error_message: str | None

async def run_db_retryable_job(
    *,
    session_factory: async_sessionmaker[AsyncSession],
    job_name: str,
    fail_until_attempt: int,
    max_attempts: int,
    parent_request_id: str | None,
    recorded_attempts: list[DbRetryAttemptRecord],
    retry_delay: float = 0.005,
) -> None:
    task_correlation_id = f"job-{uuid.uuid4().hex[:12]}"
    for attempt in range(1, max_attempts + 1):
        await asyncio.sleep(retry_delay)
        session: AsyncSession = session_factory()
        did_rollback = False
        try:
            await session.begin()
            if attempt <= fail_until_attempt:
                msg = f"Simulated failure on '{job_name}' at attempt {attempt}"
                raise RuntimeError(msg)
            # ใส่ logic เขียน DB จริงตรงนี้ เช่น session.add(Item(...))
            await session.commit()
            recorded_attempts.append(DbRetryAttemptRecord(
                job_name=job_name, task_correlation_id=task_correlation_id,
                parent_request_id=parent_request_id, attempt_number=attempt,
                status="committed", rolled_back=False, error_message=None,
            ))
            return
        except RuntimeError as exc:
            await session.rollback()
            did_rollback = True
            is_last = attempt >= max_attempts
            current: DbRetryStatus = "rolled_back_exhausted" if is_last else "rolled_back_and_retrying"
            safe_job_name = _sanitize_for_log(job_name)
            safe_parent_request_id = _sanitize_for_log(parent_request_id or "none")
            safe_max_attempts = _sanitize_for_log(max_attempts)
            safe_error = _sanitize_for_log(exc)
            logger.warning(
                "DB retry job %s job=%s task_correlation_id=%s parent_request_id=%s attempt=%d/%s rolled_back=%s error=%s",
                current, safe_job_name, task_correlation_id, safe_parent_request_id, attempt, safe_max_attempts, did_rollback, safe_error,
            )
            recorded_attempts.append(DbRetryAttemptRecord(
                job_name=job_name, task_correlation_id=task_correlation_id,
                parent_request_id=parent_request_id, attempt_number=attempt,
                status=current, rolled_back=did_rollback, error_message=str(exc),
            ))
            if is_last:
                return
        finally:
            await session.close()
