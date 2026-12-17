# app/engine/leases.py
from uuid import UUID
from app.db import get_connection

def heartbeat(task_id: UUID, worker_id: str, lease_token: UUID, lease_seconds: int) -> bool:
    with get_connection() as conn:
        row = conn.execute("""
            UPDATE execution_tasks
            SET heartbeat_at = NOW(),
                lease_expires_at = NOW() + (%s * INTERVAL '1 second'),
                updated_at = NOW()
            WHERE id = %s AND status = 'running'
              AND lease_owner = %s AND lease_token = %s AND lease_expires_at > NOW()
            RETURNING id
        """, (lease_seconds, task_id, worker_id, lease_token)).fetchone()
        return row is not None
