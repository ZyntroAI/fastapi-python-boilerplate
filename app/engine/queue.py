# app/engine/queue.py
from uuid import UUID
from app.config import settings
from app.db import get_connection

def claim_task(worker_id: str, lease_seconds: int) -> dict | None:
    with get_connection() as conn, conn.transaction():
        task = conn.execute("""
            SELECT id, tenant_id, actor_id, tool_name, input_json, idempotency_key,
                   input_hash, attempt, max_attempts
            FROM execution_tasks
            WHERE status IN ('queued', 'retry_pending')
              AND available_at <= NOW()
              AND attempt < max_attempts
            ORDER BY available_at, created_at
            FOR UPDATE SKIP LOCKED
            LIMIT 1
        """).fetchone()

        if not task:
            return None

        updated = conn.execute("""
            UPDATE execution_tasks
            SET status = 'running', attempt = attempt + 1,
                lease_owner = %s, lease_token = gen_random_uuid(),
                lease_expires_at = NOW() + (%s * INTERVAL '1 second'),
                heartbeat_at = NOW(), updated_at = NOW()
            WHERE id = %s
            RETURNING *
        """, (worker_id, lease_seconds, task["id"])).fetchone()

        conn.execute("""
            INSERT INTO execution_attempts (task_id, attempt, worker_id, status)
            VALUES (%s, %s, %s, 'running')
        """, (updated["id"], updated["attempt"], worker_id))

        conn.execute("""
            INSERT INTO execution_events (task_id, event_type, event_data)
            VALUES (%s, 'task.claimed', %s)
        """, (updated["id"], {"worker_id": worker_id, "attempt": updated["attempt"]}))

        return updated
