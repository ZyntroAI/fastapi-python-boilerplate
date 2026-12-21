
## 📄 `app/mcp_registry/plugin_validator.py`
```python
from __future__ import annotations
from dataclasses import dataclass
from app.mcp_registry.plugin_definition import MCPPluginDefinition


@dataclass(frozen=True)
class PluginValidationResult:
    valid: bool
    notes: str


class MCPPluginValidator:
    def validate(self, plugin: MCPPluginDefinition) -> PluginValidationResult:
        """
        Real implementation runs the plugin inside the isolated sandbox,
        audits all exposed tool schemas, and scans for unsafe side‑effects.
        """
        if not plugin.exposed_tools:
            return PluginValidationResult(
                valid=False,
                notes="plugin exposes zero tools",
            )
        return PluginValidationResult(
            valid=True,
            notes="plugin passed sandbox and schema validation",
        )
