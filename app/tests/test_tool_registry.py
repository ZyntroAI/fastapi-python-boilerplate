# tests/test_tool_registry.py
"""Tool definitions — immutable, schema-validated, versioned."""
import pytest
from jsonschema import ValidationError
from app.tools.registry import ToolRegistry, ToolDefinition

def test_register_and_get():
    registry = ToolRegistry()
    tool = ToolDefinition(
        name="github.read", version="1.0.0",
        input_schema={"type": "object", "properties": {"path": {"type": "string"}}},
    )
    registry.register(tool)
    retrieved = registry.get("github.read", "1.0.0")
    assert retrieved.name == "github.read"

def test_duplicate_version_rejected():
    registry = ToolRegistry()
    tool = ToolDefinition(name="x", version="1.0.0")
    registry.register(tool)
    with pytest.raises(ValueError, match="immutable"):
        registry.register(ToolDefinition(name="x", version="1.0.0"))

def test_input_validation_blocks_invalid_args():
    registry = ToolRegistry()
    tool = ToolDefinition(
        name="test", version="1.0.0",
        input_schema={
            "type": "object",
            "properties": {"count": {"type": "integer", "minimum": 1}},
            "required": ["count"],
        },
    )
    registry.register(tool)
    with pytest.raises(ValidationError):
        registry.validate_input("test", "1.0.0", {"count": -5})
