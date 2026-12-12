# app/tools/registry.py
"""
Every tool call MUST resolve to an immutable version + schema.
No unregistered tools, no drift, no implicit permissions.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
from jsonschema import Draft202012Validator, ValidationError

@dataclass(frozen=True)
class ToolDefinition:
    name: str
    version: str
    description: str = ""
    input_schema: dict[str, Any] = field(default_factory=dict)
    output_schema: dict[str, Any] = field(default_factory=dict)
    capabilities: frozenset[str] = field(default_factory=frozenset)
    requires_approval: bool = False
    max_execution_seconds: int = 300

    def __post_init__(self) -> None:
        Draft202012Validator.check_schema(self.input_schema)
        if self.output_schema:
            Draft202012Validator.check_schema(self.output_schema)

class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[tuple[str, str], ToolDefinition] = {}

    def register(self, tool: ToolDefinition) -> None:
        key = (tool.name, tool.version)
        if key in self._tools:
            raise ValueError(f"Tool version is immutable: {key}")
        self._tools[key] = tool

    def get(self, name: str, version: str = "latest") -> ToolDefinition:
        if version == "latest":
            versions = [v for n, v in self._tools if n == name]
            if not versions:
                raise LookupError(f"Tool not found: {name}")
            version = max(versions)
        key = (name, version)
        if key not in self._tools:
            raise LookupError(f"Tool not found: {key}")
        return self._tools[key]

    def validate_input(self, name: str, version: str, arguments: dict[str, Any]) -> None:
        tool = self.get(name, version)
        validator = Draft202012Validator(tool.input_schema)
        errors = list(validator.iter_errors(arguments))
        if errors:
            messages = [f"{e.json_path}: {e.message}" for e in errors[:5]]
            raise ValidationError("\n".join(messages))

# ─── Built-in Tool Definitions ──────────────
# Register these at startup, load from config in production
registry = ToolRegistry()

registry.register(ToolDefinition(
    name="github.read",
    version="1.0.0",
    description="Read file content from a GitHub repository",
    input_schema={
        "type": "object",
        "properties": {
            "owner": {"type": "string"},
            "repo": {"type": "string"},
            "path": {"type": "string"},
            "ref": {"type": "string", "default": "main"},
        },
        "required": ["owner", "repo", "path"],
        "additionalProperties": False,
    },
    capabilities=frozenset({"github.repository.read"}),
    requires_approval=False,
))

registry.register(ToolDefinition(
    name="github.write",
    version="1.0.0",
    description="Create or update a file in GitHub",
    input_schema={
        "type": "object",
        "properties": {
            "owner": {"type": "string"},
            "repo": {"type": "string"},
            "path": {"type": "string"},
            "content": {"type": "string"},
            "message": {"type": "string"},
            "branch": {"type": "string"},
        },
        "required": ["owner", "repo", "path", "content", "message"],
        "additionalProperties": False,
    },
    capabilities=frozenset({"github.repository.write"}),
    requires_approval=True,
    max_execution_seconds=60,
))
