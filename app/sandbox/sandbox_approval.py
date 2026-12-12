from __future__ import annotations
import uuid
from dataclasses import dataclass
from typing import Dict, Any, Optional


@dataclass(frozen=True)
class SandboxApprovalRequest:
    request_id: str
    tool_name: str
    arguments: Dict[str, Any]
    sandbox_result: Optional[Dict[str, Any]]
    status: str


class SandboxApprovalStore:
    def __init__(self):
        self.requests: Dict[str, SandboxApprovalRequest] = {}

    def create_request(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        sandbox_result: Optional[Dict[str, Any]],
    ) -> str:
        request_id = str(uuid.uuid4())
        self.requests[request_id] = SandboxApprovalRequest(
            request_id=request_id,
            tool_name=tool_name,
            arguments=arguments,
            sandbox_result=sandbox_result,
            status="pending_review",
        )
        return request_id

    def resolve_request(self, request_id: str, approved: bool):
        if request_id not in self.requests:
            return
        original = self.requests[request_id]
        new_status = "approved" if approved else "rejected"
        self.requests[request_id] = SandboxApprovalRequest(
            request_id=original.request_id,
            tool_name=original.tool_name,
            arguments=original.arguments,
            sandbox_result=original.sandbox_result,
            status=new_status,
        )
