"""Persistence for durable runtime tasks (Postgres via the shared connection helper).

All lease-guarded writes compare the current owner, token and expiry inside the
UPDATE so a stale worker can never finalize another worker's lease.
"""

from uuid import UUID

from app.db import get_connection
from app.engine.state_machine import TaskState


class LeaseLostError(RuntimeError):
    """Raised when the caller no longer holds the task lease."""


# State literals sourced from the state machine so SQL values cannot drift from
# the enum. Values not yet defined as enum members are kept as plain constants.
_RUNNING = TaskState.RUNNING.value
_SUCCEEDED = TaskState.SUCCEEDED.value
_FAILED = TaskState.FAILED.value
_UNKNOWN = TaskState.UNKNOWN.value
_RETRY_PENDING = "retry_pending"


class TaskRepository:
    # ------------------------------------------------------------------ #
    # Lease-guarded finalization
    # ------------------------------------------------------------------ #
    def mark_succeeded(
        self,
        task_id: UUID,
        worker_id: str,
        lease_token: UUID,
        result: dict,
    ) -> None:
        with get_connection() as conn, conn.transaction():
            row = conn.execute(
                """
                UPDATE execution_tasks
                SET status = %s,
                    result_json = %s,
                    error_code = NULL,
                    lease_owner = NULL,
                    lease_token = NULL,
                    lease_expires_at = NULL,
                    updated_at = NOW()
                WHERE id = %s
                  AND status = %s
                  AND lease_owner = %s
                  AND lease_token = %s
                  AND lease_expires_at > NOW()
                RETURNING id, attempt
                """,
                (_SUCCEEDED, result, task_id, _RUNNING, worker_id, lease_token),
            ).fetchone()

            if row is None:
                raise LeaseLostError("LEASE_LOST")

            conn.execute(
                """
                UPDATE execution_attempts
                SET status = %s, finished_at = NOW()
                WHERE task_id = %s AND attempt = %s
                """,
                (_SUCCEEDED, task_id, row["attempt"]),
            )

            conn.execute(
                """
                INSERT INTO execution_events (task_id, event_type, event_data)
                VALUES (%s, 'task.succeeded', %s)
                """,
                (task_id, {"attempt": row["attempt"]}),
            )

    def mark_failed(
        self,
        task_id: UUID,
        worker_id: str,
        lease_token: UUID,
        error_code: str,
    ) -> None:
        self._finalize(task_id, worker_id, lease_token, _FAILED, error_code)

    def mark_unknown(
        self,
        task_id: UUID,
        worker_id: str,
        lease_token: UUID,
        error_code: str,
    ) -> None:
        self._finalize(task_id, worker_id, lease_token, _UNKNOWN, error_code)

    def _finalize(
        self,
        task_id: UUID,
        worker_id: str,
        lease_token: UUID,
        status: str,
        error_code: str,
    ) -> None:
        with get_connection() as conn, conn.transaction():
            row = conn.execute(
                """
                UPDATE execution_tasks
                SET status = %s,
                    error_code = %s,
                    lease_owner = NULL,
                    lease_token = NULL,
                    lease_expires_at = NULL,
                    updated_at = NOW()
                WHERE id = %s
                  AND status = %s
                  AND lease_owner = %s
                  AND lease_token = %s
                  AND lease_expires_at > NOW()
                RETURNING id, attempt
                """,
                (status, error_code, task_id, _RUNNING, worker_id, lease_token),
            ).fetchone()

            if row is None:
                raise LeaseLostError("LEASE_LOST")

            conn.execute(
                """
                UPDATE execution_attempts
                SET status = %s, error_code = %s, finished_at = NOW()
                WHERE task_id = %s AND attempt = %s
                """,
                (status, error_code, task_id, row["attempt"]),
            )

            conn.execute(
                """
                INSERT INTO execution_events (task_id, event_type, event_data)
                VALUES (%s, %s, %s)
                """,
                (task_id, f"task.{status}", {"error_code": error_code}),
            )

    # ------------------------------------------------------------------ #
    # Retry scheduling (lease-guarded, returns False when the lease moved on)
    # ------------------------------------------------------------------ #
    def schedule_retry(
        self,
        task_id: UUID,
        worker_id: str,
        lease_token: UUID,
        error_code: str,
        delay_seconds: float,
    ) -> bool:
        with get_connection() as conn, conn.transaction():
            row = conn.execute(
                """
                UPDATE execution_tasks
                SET status = %s,
                    error_code = %s,
                    available_at = NOW() + make_interval(secs => %s),
                    lease_owner = NULL,
                    lease_token = NULL,
                    lease_expires_at = NULL,
                    updated_at = NOW()
                WHERE id = %s
                  AND status = %s
                  AND lease_owner = %s
                  AND lease_token = %s
                  AND lease_expires_at > NOW()
                RETURNING id, attempt
                """,
                (
                    _RETRY_PENDING,
                    error_code,
                    delay_seconds,
                    task_id,
                    _RUNNING,
                    worker_id,
                    lease_token,
                ),
            ).fetchone()

            if row is None:
                return False

            # Close out the current attempt timing. TODO: set the attempt row's
            # status to the value your execution_attempts status check allows.
            conn.execute(
                """
                UPDATE execution_attempts
                SET error_code = %s, finished_at = NOW()
                WHERE task_id = %s AND attempt = %s
                """,
                (error_code, task_id, row["attempt"]),
            )

            conn.execute(
                """
                INSERT INTO execution_events (task_id, event_type, event_data)
                VALUES (%s, 'task.retry_scheduled', %s)
                """,
                (
                    task_id,
                    {
                        "attempt": row["attempt"],
                        "delay_seconds": delay_seconds,
                        "error_code": error_code,
                    },
                ),
            )
            return True

    # ------------------------------------------------------------------ #
    # Reads
    # ------------------------------------------------------------------ #
    def get(self, task_id: UUID, tenant_id: str) -> dict | None:
        with get_connection() as conn:
            row = conn.execute(
                """
                SELECT *,
                       (status = 'running' AND lease_expires_at > NOW()) AS is_leased
                FROM execution_tasks
                WHERE id = %s AND tenant_id = %s
                """,
                (task_id, tenant_id),
            ).fetchone()
        return dict(row) if row is not None else None

    def get_events(self, task_id: UUID, limit: int = 100) -> list[dict]:
        limit = max(1, min(int(limit), 500))
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT event_type, event_data, created_at
                FROM execution_events
                WHERE task_id = %s
                ORDER BY id DESC
                LIMIT %s
                """,
                (task_id, limit),
            ).fetchall()
        return [dict(row) for row in rows]

    def is_approval_valid(self, task_id: UUID, tenant_id: str, input_hash: str) -> bool:
        with get_connection() as conn:
            row = conn.execute(
                """
                SELECT 1
                FROM approval_requests
                WHERE task_id = %s
                  AND tenant_id = %s
                  AND approved_input_hash = %s
                  AND status = 'approved'
                  AND expires_at > NOW()
                """,
                (task_id, tenant_id, input_hash),
            ).fetchone()
        return row is not None
