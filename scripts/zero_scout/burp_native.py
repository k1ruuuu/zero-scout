"""Native Burp MCP descriptor: inspect config, then call only with explicit permission."""
from __future__ import annotations

from .mcp_metadata import inspect_config
from .tool_mcp import MCPClient
from .tool_permissions import allows


def connect(config_path, *, scope: str, permission_db=None, call: str | None = None,
            arguments: dict | None = None) -> dict:
    metadata = inspect_config(config_path)
    result = {"schema_version": 1, "metadata": metadata, "host_config_changed": False,
              "connection_attempted": False, "authorization_granted": False}
    if not metadata["burp_declared"] or metadata["transport_shape"] != "command":
        return result

    # Inspect-only is the default. A grant is required even to start a process.
    if permission_db is None or not allows(permission_db, "burpsuite", "mcp-call", scope):
        if call is not None:
            raise ValueError("permission denied for burpsuite/mcp-call")
        return result

    # The command comes from the local declaration; rebuild the minimal server shape.
    from .local_input import read_local_yaml

    raw = read_local_yaml(config_path)
    command = raw.get("server_command")
    if not isinstance(command, list) or not command:
        for name, value in (raw.get("mcpServers") or {}).items():
            if (name.casefold() in ("burp", "burpsuite", "burp-suite")
                    and isinstance(value, dict) and isinstance(value.get("command"), list)):
                command = value["command"]
                break
    if not isinstance(command, list) or not command:
        return result

    with MCPClient({"schema_version": 1, "server_command": command}) as client:
        result["connection_attempted"] = True
        tools = client.tools()
        response = {"tools": [row.get("name") for row in tools if isinstance(row, dict)]}
        if call is not None:
            if permission_db is None or not allows(permission_db, "burpsuite", "mcp-call", scope):
                raise ValueError("permission denied for burpsuite/mcp-call")
            response["call"] = client.call(call, arguments or {})
        result["response"] = response
    return result
