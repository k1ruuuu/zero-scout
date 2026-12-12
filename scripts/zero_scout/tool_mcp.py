"""Operator-configured MCP client for Burp Suite. No host config is modified."""
from __future__ import annotations

import json
import subprocess
from queue import Queue, Empty
from threading import Thread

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
        if not isinstance(timeout, (int, float)) or not 0 < timeout <= 300:
            raise ValueError("timeout must be between 0 and 300 seconds")
        self.timeout = timeout
        self.process = None

    def __enter__(self):
        self.process = subprocess.Popen(
            self.command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, bufsize=1,
        )
        return self

    def __exit__(self, *exc):
        if self.process:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=5)
            for stream in (self.process.stdin, self.process.stdout):
                stream.close()
            self.process = None

    def request(self, method: str, params: dict | None = None) -> dict:
        if self.process is None:
            raise ValueError("MCP client is not started")
        message = {"jsonrpc": "2.0", "id": 1, "method": method}
        if params is not None:
            message["params"] = params
        wire = json.dumps(message) + "\n"
        if len(wire.encode("utf-8")) > 2 * 1024 * 1024:
            raise ValueError("MCP request exceeds size limit")
        process = self.process
        output = Queue(maxsize=1)

        def exchange():
            try:
                process.stdin.write(wire)
                process.stdin.flush()
                output.put(process.stdout.readline(2 * 1024 * 1024 + 1))
            except (OSError, ValueError) as exc:
                output.put(exc)

        worker = Thread(target=exchange, daemon=True)
        worker.start()
        try:
            line = output.get(timeout=self.timeout)
        except Empty as exc:
            process.kill()
            process.wait(timeout=5)
            worker.join(timeout=1)
            raise ValueError("MCP response timed out") from exc
        if isinstance(line, Exception) or not line:
            raise ValueError("MCP server closed the stream")
        if len(line.encode("utf-8")) > 2 * 1024 * 1024 or not line.endswith("\n"):
            raise ValueError("MCP response exceeds limit or is incomplete")
        response = json.loads(line)
        if not isinstance(response, dict):
            raise ValueError("invalid MCP response")
        if response.get("error"):
            raise ValueError("MCP server returned an error")
        result = response.get("result", {})
        if not isinstance(result, dict):
            raise ValueError("invalid MCP result")
        return result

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
    if db is None or not allows(db, "burpsuite", "mcp-call", scope):
        raise ValueError("permission denied for burpsuite/mcp-call")
    with MCPClient(config) as client:
        result = client.call(name, arguments)
    return {"tool": name, "result": result, "permission": "granted",
            "host_config_changed": False, "authorization_granted": False}
