"""Operator-configured MCP client for Burp Suite. No host config is modified."""
from __future__ import annotations

import json
import subprocess

from .schema_tools import load_yaml
from .tool_permissions import allows


def load_config(path):
    return load_yaml(path)


class MCPClient:
    def __init__(self, config: dict, *, timeout: int = 30):
        if (not isinstance(config, dict) or type(config.get("schema_version")) is not int
                or config["schema_version"] != 1 or not isinstance(config.get("server_command"), list)
                or not config["server_command"]):
            raise ValueError("MCP config requires schema_version 1 and server_command")
        if any(not isinstance(part, str) or not part for part in config["server_command"]):
            raise ValueError("server_command must be a list of strings")
        self.command = config["server_command"]
        self.timeout = timeout
        self.process = None

    def __enter__(self):
        self.process = subprocess.Popen(
            self.command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True, bufsize=1,
        )
        return self

    def __exit__(self, *exc):
        if self.process:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
            self.process = None

    def request(self, method: str, params: dict | None = None) -> dict:
        if self.process is None:
            raise ValueError("MCP client is not started")
        message = {"jsonrpc": "2.0", "id": 1, "method": method}
        if params is not None:
            message["params"] = params
        self.process.stdin.write(json.dumps(message) + "\n")
        self.process.stdin.flush()
        line = self.process.stdout.readline()
        if not line:
            stderr = self.process.stderr.read()
            raise ValueError(f"MCP server closed the stream: {stderr[:200]}")
        response = json.loads(line)
        if response.get("error"):
            raise ValueError(f"MCP error: {response['error']}")
        return response.get("result", {})

    def tools(self) -> list[dict]:
        result = self.request("tools/list")
        tools = result.get("tools")
        return tools if isinstance(tools, list) else []

    def call(self, name: str, arguments: dict) -> dict:
        if not isinstance(name, str) or not name:
            raise ValueError("tool name must be nonempty")
        return self.request("tools/call", {"name": name, "arguments": arguments})


def guarded_call(config: dict, *, db=None, scope: str, name: str, arguments: dict) -> dict:
    if not isinstance(scope, str) or not scope.strip():
        raise ValueError("scope is required")
    if db is not None and not allows(db, "burpsuite", "mcp-call", scope):
        raise ValueError("permission denied for burpsuite/mcp-call")
    with MCPClient(config) as client:
        result = client.call(name, arguments)
    return {"tool": name, "result": result, "permission": "granted" if db else "not-checked",
            "host_config_changed": False, "authorization_granted": False}
