# app/engine/recovery.py
import logging
from datetime import timedelta
from app.db import get_connection

logger = logging.getLogger(__name__)

def recover_expired_tasks() -> dict[str, int]:
    """
    Conservative recovery policy:
    - NEVER blindly re-run write operations after lease loss
    - Mark as UNKNOWN → requires reconciliation per-adapter
    """
    marked_unknown = 0

    with get_connection() as conn, conn.transaction():
        expired = conn.execute("""
            SELECT id, tool_name, attempt
            FROM execution_tasks
            WHERE status = 'running' AND lease_expires_at < NOW()
            FOR UPDATE SKIP LOCKED
        """).fetchall()

        for task in expired:
            conn.execute("""
                UPDATE execution_tasks
                SET status = 'unknown', error_code = 'WORKER_LEASE_EXPIRED',
                    lease_owner = NULL, lease_token = NULL, lease_expires_at = NULL,
                    updated_at = NOW()
                WHERE id = %s
            """, (task["id"],))

            conn.execute("""
                INSERT INTO execution_events (task_id, event_type, event_data)
                VALUES (%s, 'task.recovery_required', %s)
            """, (task["id"], {"reason": "worker_lease_expired", "attempt": task["attempt"]}))

            logger.warning(f"Task {task['id']}: lease expired → marked UNKNOWN")
            marked_unknown += 1

    return {"marked_unknown": marked_unknown}

def reconcile_unknown_task(task_id: UUID, adapter) -> str:
    """
    Reconcile an UNKNOWN task with the external provider.
    Returns: 'succeeded' | 'not_found' | 'unknown'
    """
    with get_connection() as conn:
        task = conn.execute("""
            SELECT idempotency_key, input_hash, status
            FROM execution_tasks WHERE id = %s
        """, (task_id,)).fetchone()

        if not task or task["status"] != "unknown":
            return "unknown"

        outcome = adapter.reconcile(task["idempotency_key"], task["input_hash"])

        if outcome == "succeeded":
            conn.execute("""
                UPDATE execution_tasks
                SET status = 'succeeded', updated_at = NOW()
                WHERE id = %s
            """, (task_id,))
            conn.execute("""
                INSERT INTO execution_events (task_id, event_type, event_data)
                VALUES
# app/engine/recovery.py (continued)
            """, (task_id, 'task.reconciled', {'outcome': 'succeeded'}))
            logger.info(f"Task {task_id}: reconciled → SUCCEEDED")

        elif outcome == 'not_found':
            conn.execute("""
                UPDATE execution_tasks
                SET status = 'queued', available_at = NOW(), updated_at = NOW()
                WHERE id = %s
            """, (task_id,))
            conn.execute("""
                INSERT INTO execution_events (task_id, event_type, event_data)
                VALUES (%s, 'task.reconciled', %s)
            """, (task_id, 'not_found', {'action': 'requeued'}))
            logger.info(f"Task {task_id}: reconciled → NOT FOUND → requeued")

        return outcome
