from app.mcp_registry.plugin_definition import MCPPluginDefinition
from app.mcp_registry.plugin_validator import MCPPluginValidator
from app.mcp_registry.plugin_store import MCPPluginStore


def test_plugin_validation():
    validator = MCPPluginValidator()
    good_plugin = MCPPluginDefinition(
        plugin_id="mcp‑file‑reader",
        name="File Reader MCP Adapter",
        version="v1.0.0",
        description="Read static document files",
        exposed_tools=["file.read"],
        schema_declaration={},
    )
    result = validator.validate(good_plugin)
    assert result.valid


def test_plugin_submission_lifecycle():
    store = MCPPluginStore()
    plugin = MCPPluginDefinition("p1", "Demo", "v1", "", ["demo.call"], {})
    sub_id = store.submit(plugin, "submitter‑01")
    sub = store.get(sub_id)
    assert sub.status == "submitted"
    validator = MCPPluginValidator()
    validation = validator.validate(plugin)
    store.apply_validation(sub_id, validation)
    validated = store.get(sub_id)
    assert validated.status == "validated"
