"""Permission-gated operator-supplied tool actions. Nothing runs without --execute + grant."""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from .schema_tools import load_yaml
from .tool_permissions import allows

ACTIONS = ("install", "update", "rollback", "harvest", "refresh", "benchmark")


def load_plan(path: str | Path) -> dict:
    return load_yaml(path)


def _commands(value: object) -> list[list[str]]:
    if not isinstance(value, list) or not value:
        raise ValueError("command list must be nonempty")
    result = []
    for row in value:
        if (not isinstance(row, list) or not row
                or any(not isinstance(part, str) or not part for part in row)):
            raise ValueError("commands must be lists of nonempty strings")
        result.append(row)
    return result


def _state(path: Path | None, tool_id: str, payload: dict | None = None) -> dict | None:
    if path is None:
        return None
    if payload is not None:
        document = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {"schema_version": 1, "tools": {}}
        document["tools"][tool_id] = payload
        path.write_text(json.dumps(document, sort_keys=True), encoding="utf-8")
        return payload
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8")).get("tools", {}).get(tool_id)


def apply(plan: object, *, db: Path | None = None, execute: bool = False, state: Path | None = None) -> dict:
    if (not isinstance(plan, dict) or set(plan) != {"schema_version", "authorization_ref", "actions"}
            or type(plan["schema_version"]) is not int or plan["schema_version"] != 1):
        raise ValueError("plan requires schema_version 1, authorization_ref and actions")
    scope = plan["authorization_ref"]
    if not isinstance(scope, str) or not scope.strip():
        raise ValueError("authorization_ref must be a nonempty string")
    actions = plan["actions"]
    if not isinstance(actions, list) or not actions or len(actions) > 100:
        raise ValueError("actions must be a bounded nonempty list")

    results = []
    for index, row in enumerate(actions):
        label = f"actions[{index}]"
        if not isinstance(row, dict):
            raise ValueError(f"{label} must be a mapping")
        tool_id, action = row.get("tool_id"), row.get("action")
        if not isinstance(tool_id, str) or not tool_id.strip() or action not in ACTIONS:
            raise ValueError(f"{label}: invalid tool_id or action")
        commands = _commands(row.get("commands"))
        permitted = db is not None and allows(db, tool_id, action, scope)
        entry = {"tool_id": tool_id, "action": action, "command_count": len(commands),
                 "permission": "granted" if permitted else "denied", "executed": False,
                 "exit_codes": []}
        if execute and not permitted:
            raise ValueError(f"{label}: permission denied for {tool_id}/{action}")
        if execute:
            prior = _state(state, tool_id) if action == "rollback" else None
            fallback = prior.get("commands") if prior else row.get("rollback_commands")
            run_list = commands if action != "rollback" else (fallback or commands)
            for command in _commands(run_list):
                completed = subprocess.run(command, capture_output=True, text=True, check=False)
                entry["exit_codes"].append(completed.returncode)
            entry["executed"] = True
            if action == "update":
                _state(state, tool_id, {
                    "schema": 1, "tool_id": tool_id, "from_version": row.get("from_version"),
                    "to_version": row.get("to_version"), "commands": commands,
                    "rollback_commands": _commands(row.get("rollback_commands", [])) or None,
                    "recorded_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                })
            if prior:
                _state(state, tool_id, None)
        results.append(entry)

    return {"schema_version": 1, "authorization_ref": scope, "results": results,
            "execution": execute, "state_path": str(state) if state else None,
            "plan_digest": sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest(),
            "authorization_granted": False}
