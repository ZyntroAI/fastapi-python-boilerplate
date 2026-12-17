from __future__ import annotations
import uuid
from typing import Dict, Optional
from app.tool_portal.tool_request import ToolAccessRequest
from app.tool_portal.request_reviewer import ReviewDecision


class ToolRequestStore:
    def __init__(self):
        self.requests: Dict[str, ToolAccessRequest] = {}

    def create(
        self,
        tenant_id: str,
        requesting_user_id: str,
        tool_name: str,
        justification: str,
    ) -> str:
        request_id = str(uuid.uuid4())
        self.requests[request_id] = ToolAccessRequest(
            request_id=request_id,
            tenant_id=tenant_id,
            requesting_user_id=requesting_user_id,
            tool_name=tool_name,
            justification=justification,
            status="pending",
            restriction_notes=None,
        )
        return request_id

    def apply_review(self, request_id: str, decision: ReviewDecision):
        req = self.requests.get(request_id)
        if req is None:
            return
        self.requests[request_id] = ToolAccessRequest(
            request_id=req.request_id,
            tenant_id=req.tenant_id,
            requesting_user_id=req.requesting_user_id,
            tool_name=req.tool_name,
            justification=req.justification,
            status=decision.new_status,
            restriction_notes=decision.restriction_notes,
        )

    def get(self, request_id: str) -> Optional[ToolAccessRequest]:
        return self.requests.get(request_id)
