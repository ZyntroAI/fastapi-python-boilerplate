"""Transactional outbox.

At-least-once delivery with:
* atomic batch claiming via ``FOR UPDATE SKIP LOCKED`` plus claim timestamps;
* retries after claim expiry (attempt counter);
* dead-letter queue after ``max_attempts``;
* retention cleanup for published events.
"""

from collections.abc import Sequence

from app.config import settings
from app.db import get_connection


def _as_dicts(rows: Sequence[object]) -> list[dict]:
    return [dict(row) for row in rows]


def claim_outbox_batch(limit: int = 50, lease_seconds: int | None = None) -> list[dict]:
    """Claim a batch of pending (or expired-claim) events atomically.

    Rows are stamped with ``claimed_by`` / ``claim_expires_at`` and the attempt
    counter bumped. Expired claims are reclaimed by another worker. The caller
    must follow up with :func:`mark_published` or :func:`mark_failed`.
    """
    limit = max(1, min(int(limit), 500))
    lease_seconds = int(lease_seconds or settings.lease_seconds)

    with get_connection() as conn, conn.transaction():
        rows = conn.execute(
            """
            UPDATE outbox_events
            SET claimed_by = %s,
                claimed_at = NOW(),
                claim_expires_at = NOW() + make_interval(secs => %s),
                attempt = attempt + 1
            WHERE id IN (
                SELECT id
                FROM outbox_events
                WHERE published_at IS NULL
                  AND (claimed_at IS NULL OR claim_expires_at < NOW())
                ORDER BY id
                LIMIT %s
                FOR UPDATE SKIP LOCKED
            )
            RETURNING id, aggregate_id, event_type, payload, attempt
            """,
            (settings.worker_id, lease_seconds, limit),
        ).fetchall()
    return _as_dicts(rows)


def mark_published(event_ids: Sequence[int]) -> None:
    """Mark events delivered successfully and release their claims."""
    if not event_ids:
        return
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE outbox_events
            SET published_at = NOW(),
                claimed_by = NULL,
                claimed_at = NULL,
                claim_expires_at = NULL
            WHERE id = ANY(%s)
            """,
            (list(event_ids),),
        )


def mark_failed(event_id: int, error: str, max_attempts: int | None = None) -> None:
    """Release the claim so the event can be retried; dead-letter it after
    ``max_attempts`` (defaults to ``settings.max_attempts``)."""
    max_attempts = int(max_attempts or settings.max_attempts)

    with get_connection() as conn, conn.transaction():
        conn.execute(
            """
            UPDATE outbox_events
            SET claimed_by = NULL,
                claimed_at = NULL,
                claim_expires_at = NULL,
                last_error = %s
            WHERE id = %s
            """,
            (error, event_id),
        )

        row = conn.execute(
            "SELECT attempt FROM outbox_events WHERE id = %s",
            (event_id,),
        ).fetchone()

        if row is not None and row["attempt"] >= max_attempts:
            conn.execute(
                """
                INSERT INTO outbox_dlq (event_id, error, failed_at)
                VALUES (%s, %s, NOW())
                """,
                (event_id, error),
            )
            conn.execute(
                "DELETE FROM outbox_events WHERE id = %s",
                (event_id,),
            )


def cleanup_old_events(retention_days: int = 7) -> int:
    """Delete only *published* events older than the retention window."""
    retention_days = max(1, int(retention_days))
    with get_connection() as conn:
        result = conn.execute(
            """
            DELETE FROM outbox_events
            WHERE published_at IS NOT NULL
              AND published_at < NOW() - make_interval(days => %s)
            """,
            (retention_days,),
        )
        return result.rowcount
