from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, List, Optional


@dataclass(frozen=True)
class MCPPluginDefinition:
    plugin_id: str
    name: str
    version: str
    description: str
    exposed_tools: List[str]
    schema_declaration: Dict[str, Any]


@dataclass(frozen=True)
class PluginSubmission:
    submission_id: str
    plugin: MCPPluginDefinition
    submitter_id: str
    status: str  # submitted, validated, rejected, enabled
    validation_notes: Optional[str]
