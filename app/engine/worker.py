# app/engine/worker.py
import asyncio
import logging
from uuid import UUID

from app.config import settings
from app.engine.queue import claim_task
from app.engine.leases import heartbeat
from app.engine.retry import schedule_retry
from app.adapters.base import ToolFailure

logger = logging.getLogger(__name__)

class Worker:
    def __init__(self, registry, repository, approval_service):
        self.registry = registry
        self.repository = repository
        self.approval_service = approval_service
        self.worker_id = settings.worker_id

    async def run_once(self) -> bool:
        task = claim_task(self.worker_id, settings.lease_seconds)
        if not task:
            return False

        task_id = task["id"]
        lease_token = task["lease_token"]
        input_json = task["input_json"]
        input_hash = task["input_hash"]
        idempotency_key = task["idempotency_key"]
        tenant_id = task["tenant_id"]
        attempt = task["attempt"]
        max_attempts = task["max_attempts"]

        try:
            spec, adapter = self.registry.get(task["tool_name"])

            # Re-check approval inside worker — critical safety gate
            if spec.requires_approval:
                if not self.repository.is_approval_valid(task_id, tenant_id, input_hash):
                    self.repository.mark_failed(task_id, self.worker_id, lease_token, "APPROVAL_INVALID")
                    logger.warning(f"Task {task_id}: approval invalid/expired")
                    return True

            # Heartbeat background task
            heartbeat_task = asyncio.create_task(self._heartbeat_loop(task_id, lease_token))

            try:
                result = await asyncio.wait_for(
                    adapter.execute(input_json, idempotency_key),
                    timeout=settings.task_timeout_seconds,
                )
                self.repository.mark_succeeded(task_id, self.worker_id, lease_token, result.data)
                logger.info(f"Task {task_id}: succeeded (attempt {attempt})")

            finally:
                heartbeat_task.cancel()
                try:
                    await heartbeat_task
                except asyncio.CancelledError:
                    pass

        except asyncio.TimeoutError:
            logger.warning(f"Task {task_id}: timeout — marking as UNKNOWN")
            self.repository.mark_unknown(task_id, self.worker_id, lease_token, "EXECUTION_TIMEOUT")

        except ToolFailure as exc:
            logger.warning(f"Task {task_id}: failed — {exc.code}")
            if exc.outcome_unknown:
                self.repository.mark_unknown(task_id, self.worker_id, lease_token, exc.code)
            elif exc.retryable and attempt < max_attempts:
                scheduled = schedule_retry(
                    task_id, self.worker_id, lease_token,
                    exc.code, attempt, max_attempts,
                )
                if not scheduled:
                    self.repository.mark_failed(task_id, self.worker_id, lease_token, exc.code)
            else:
                self.repository.mark_failed(task_id, self.worker_id, lease_token, exc.code)

        except Exception as exc:
            logger.exception(f"Task {task_id}: unexpected error")
            self.repository.mark_failed(task_id, self.worker_id, lease_token, "UNEXPECTED_ERROR")

        return True

    async def _heartbeat_loop(self, task_id: UUID, lease_token: UUID):
        while True:
            await asyncio.sleep(settings.heartbeat_seconds)
            ok = heartbeat(task_id, self.worker_id, lease_token, settings.lease_seconds)
            if not ok:
                logger.warning(f"Task {task_id}: lease lost — aborting execution")
                raise RuntimeError("LEASE_LOST")
