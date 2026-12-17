# app/engine/approvals.py
from uuid import UUID
from datetime import timedelta
from app.db import get_connection

class ApprovalService:
    EXPIRY_MINUTES = 30

    def approve(
        self,
        approval_id: UUID,
        tenant_id: str,
        reviewer_id: str,
        has_approve_scope: bool,
    ) -> bool:
        if not has_approve_scope:
            raise PermissionError("Missing scope: gateway:approve")

        with get_connection() as conn, conn.transaction():
            approval = conn.execute("""
                SELECT * FROM approval_requests
                WHERE id = %s AND tenant_id = %s
                FOR UPDATE
            """, (approval_id, tenant_id)).fetchone()

            if not approval or approval["status"] != "pending":
                return False

            if approval["requested_by"] == reviewer_id:
                raise PermissionError("Self-approval not allowed")

            updated = conn.execute("""
                UPDATE approval_requests
                SET status = 'approved', approved_by = %s, reviewed_at = NOW()
                WHERE id = %s
                  AND status = 'pending'
                  AND expires_at > NOW()
                RETURNING task_id
            """, (reviewer_id, approval_id)).fetchone()

            if not updated:
                return False

            task = conn.execute("""
                UPDATE execution_tasks
                SET status = 'queued', available_at = NOW(), updated_at = NOW()
                WHERE id = %s
                  AND tenant_id = %s
                  AND status = 'awaiting_approval'
                  AND input_hash = %s
                RETURNING id
            """, (updated["task_id"], tenant_id, approval["approved_input_hash"])).fetchone()

            if not task:
                raise RuntimeError("APPROVAL_TASK_MISMATCH")

            conn.execute("""
                INSERT INTO execution_events (task_id, event_type, event_data)
                VALUES (%s, 'approval.approved', %s)
            """, (task["id"], {"reviewer_id": reviewer_id}))
            return True

    def reject(self, approval_id: UUID, tenant_id: str, reviewer_id: str) -> bool:
        with get_connection() as conn, conn.transaction():
            approval = conn.execute("""
                SELECT task_id FROM approval_requests
                WHERE id = %s AND tenant_id = %s AND status = 'pending'
            """, (approval_id, tenant_id)).fetchone()
            if not approval:
                return False

            conn.execute("""
                UPDATE approval_requests
                SET status = 'rejected', reviewed_at = NOW()
                WHERE id = %s
            """, (approval_id,))

            conn.execute("""
                UPDATE execution_tasks
                SET status = 'failed', error_code = 'APPROVAL_REJECTED', updated_at = NOW()
                WHERE id = %s AND status = 'awaiting_approval'
            """, (approval["task_id"],))

            conn.execute("""
                INSERT INTO execution_events (task_id, event_type, event_data)
                VALUES (%s, 'approval.rejected', %s)
            """, (approval["task_id"], {"reviewer_id": reviewer_id}))
            return True
