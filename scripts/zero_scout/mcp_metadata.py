"""Inspect local MCP declaration shapes, without opening connections or launching code.

Only presence and shape metadata are emitted. Never translate, write, enable or
execute configurations. A declared transport does not prove connectivity.
"""
from __future__ import annotations

import json
from pathlib import Path
import tomllib

from .local_input import read_local_yaml

MAX_BYTES = 1024 * 1024


def _pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate JSON key")
        out[key] = value
    return out


def _reject_constant(value):
    raise ValueError("non-finite JSON number")


def inspect_config(path: Path) -> dict:
    if path.is_symlink() or not path.is_file():
        raise ValueError("configuration must be a local regular file")
    with path.open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("configuration exceeds 1 MiB")
    suffix = path.suffix.lower()
    if suffix in (".yaml", ".yml"):
        data = read_local_yaml(path)
    elif suffix == ".toml":
        data = tomllib.loads(raw.decode("utf-8"))
    elif suffix in (".json", ".example"):
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs,
                          parse_constant=_reject_constant)
    else:
        raise ValueError("unsupported configuration format")
    if not isinstance(data, dict):
        raise ValueError("configuration must be a mapping")
    containers = []
    for key in ("mcpServers", "mcp_servers"):
        if key in data:
            containers.append((key, data[key]))
    if "mcp" in data:
        nested = data["mcp"]
        if not isinstance(nested, dict):
            raise ValueError("invalid mcp container")
        containers.append(("mcp.servers" if "servers" in nested else "mcp",
                           nested.get("servers", nested)))
    if "server_command" in data:
        containers.append(("zero-scout-operator", {"burp": {"command": data["server_command"]}}))
    if len(containers) != 1:
        raise ValueError("expected exactly one recognized declaration container")
    shape, servers = containers[0]
    if not isinstance(servers, dict) or len(servers) > 256:
        raise ValueError("invalid declaration collection")
    entries = [row for name, row in servers.items()
               if isinstance(name, str) and name.casefold() in ("burp", "burpsuite", "burp-suite")]
    if len(entries) > 1:
        raise ValueError("ambiguous Burp declarations")
    result = {"container_shape": shape, "burp_declared": bool(entries),
              "command_declared": False, "url_declared": False,
              "transport_shape": "absent", "configuration_changed": False,
              "connection_attempted": False, "runtime_verified": False}
    if not entries:
        return result
    row = entries[0]
    if not isinstance(row, dict):
        raise ValueError("Burp declaration must be a mapping")
    command = row.get("command")
    command_declared = (isinstance(command, str) and bool(command.strip()) or
                        isinstance(command, list) and bool(command) and
                        all(isinstance(part, str) and bool(part.strip()) for part in command))
    url = row.get("url")
    url_declared = isinstance(url, str) and bool(url.strip())
    if ("command" in row and not command_declared) or ("url" in row and not url_declared):
        raise ValueError("invalid command or URL declaration shape")
    result.update(command_declared=command_declared, url_declared=url_declared,
                  transport_shape=("ambiguous" if command_declared and url_declared else
                                   "command" if command_declared else "url" if url_declared else "unknown"))
    return result
