# app/engine/task_service.py
import hashlib
import json
from uuid import uuid4, UUID
from app.db import get_connection

def create_task(
    tenant_id: str,
    actor_id: str,
    tool_name: str,
    arguments: dict,
    idempotency_key: str,
    requires_approval: bool,
    max_attempts: int = 5,
) -> dict:
    encoded = json.dumps(arguments, sort_keys=True, separators=(",", ":"))
    input_hash = hashlib.sha256(encoded.encode()).hexdigest()
    initial_state = "awaiting_approval" if requires_approval else "queued"

    with get_connection() as conn, conn.transaction():
        task = conn.execute("""
            INSERT INTO execution_tasks (
                tenant_id, actor_id, tool_name, input_json, input_hash,
                idempotency_key, status, max_attempts
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (tenant_id, idempotency_key) DO NOTHING
            RETURNING *
        """, (
            tenant_id, actor_id, tool_name, arguments, input_hash,
            idempotency_key, initial_state, max_attempts,
        )).fetchone()

        if task is None:
            existing = conn.execute("""
                SELECT * FROM execution_tasks
                WHERE tenant_id = %s AND idempotency_key = %s
            """, (tenant_id, idempotency_key)).fetchone()

            if existing["input_hash"] != input_hash:
                raise ValueError("Idempotency key reused with different input")
            return existing

        conn.execute("""
            INSERT INTO execution_events (task_id, event_type, event_data)
            VALUES (%s, 'task.created', %s)
        """, (task["id"], {"tool_name": tool_name}))

        if requires_approval:
            conn.execute("""
                INSERT INTO approval_requests (
                    task_id, tenant_id, requested_by, approved_input_hash,
                    status, expires_at
                )
                VALUES (%s, %s, %s, %s, 'pending', NOW() + INTERVAL '30 minutes')
            """, (task["id"], tenant_id, actor_id, input_hash))
        else:
            conn.execute("""
                INSERT INTO outbox_events (aggregate_id, event_type, payload)
                VALUES (%s, 'task.created', %s)
            """, (task["id"], {"task_id": str(task["id"])}))

        return task
