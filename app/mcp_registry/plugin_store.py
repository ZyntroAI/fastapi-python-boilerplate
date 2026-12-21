from __future__ import annotations
import uuid
from typing import Dict, Optional
from app.mcp_registry.plugin_definition import MCPPluginDefinition, PluginSubmission
from app.mcp_registry.plugin_validator import PluginValidationResult


class MCPPluginStore:
    def __init__(self):
        self.submissions: Dict[str, PluginSubmission] = {}

    def submit(self, plugin: MCPPluginDefinition, submitter_id: str) -> str:
        submission_id = str(uuid.uuid4())
        self.submissions[submission_id] = PluginSubmission(
            submission_id=submission_id,
            plugin=plugin,
            submitter_id=submitter_id,
            status="submitted",
            validation_notes=None,
        )
        return submission_id

    def apply_validation(self, submission_id: str, result: PluginValidationResult):
        sub = self.submissions.get(submission_id)
        if sub is None:
            return
        new_status = "validated" if result.valid else "rejected"
        self.submissions[submission_id] = PluginSubmission(
            submission_id=sub.submission_id,
            plugin=sub.plugin,
            submitter_id=sub.submitter_id,
            status=new_status,
            validation_notes=result.notes,
        )

    def enable(self, submission_id: str):
        sub = self.submissions.get(submission_id)
        if sub is None or sub.status != "validated":
            return
        self.submissions[submission_id] = PluginSubmission(
            submission_id=sub.submission_id,
            plugin=sub.plugin,
            submitter_id=sub.submitter_id,
            status="enabled",
            validation_notes=sub.validation_notes,
        )

    def get(self, submission_id: str) -> Optional[PluginSubmission]:
        return self.submissions.get(submission_id)
