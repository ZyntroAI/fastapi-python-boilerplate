# app/engine/retry.py
import random
from datetime import timedelta

def retry_delay(attempt: int, base_seconds: int = 2, max_seconds: int = 300) -> float:
    exponential = min(max_seconds, base_seconds * (2 ** max(0, attempt - 1)))
    return exponential + random.uniform(0.0, exponential * 0.2)

def should_retry(attempt: int, max_attempts: int, retryable: bool) -> bool:
    return retryable and attempt < max_attempts

def schedule_retry(
    task_id: UUID,
    worker_id: str,
    lease_token: UUID,
    error_code: str,
    attempt: int,
    max_attempts: int,
) -> bool:
    delay = retry_delay(attempt)
    if not should_retry(attempt, max_attempts, retryable=True):
        return False

    with get_connection() as conn, conn.transaction():
        row = conn.execute("""
            UPDATE execution_tasks
            SET status = 'retry_pending',
                error_code = %s,
                available_at = NOW() + (%s * INTERVAL '1 second'),
                lease_owner = NULL,
                lease_token = NULL,
                lease_expires_at = NULL,
                updated_at = NOW()
            WHERE id = %s
              AND status = 'running'
              AND lease_owner = %s
              AND lease_token = %s
              AND lease_expires_at > NOW()
            RETURNING id
        """, (error_code, delay, task_id, worker_id, lease_token)).fetchone()

        if not row:
            return False

        conn.execute("""
            INSERT INTO execution_events (task_id, event_type, event_data)
            VALUES (%s, 'task.retry_scheduled', %s)
        """, (task_id, {"attempt": attempt, "delay_seconds": delay, "error_code": error_code}))
        return True
