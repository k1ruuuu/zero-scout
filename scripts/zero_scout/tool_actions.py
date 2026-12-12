"""Permission-gated operator-supplied tool actions. Nothing runs without --execute + grant."""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import json
import os
import shutil
import tempfile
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


def _identity(commands):
    result = []
    for command in _commands(commands):
        executable = shutil.which(command[0])
        if executable is None:
            raise ValueError("approved executable is unavailable")
        path = Path(executable).resolve(strict=True)
        if not path.is_file():
            raise ValueError("approved executable must be a regular file")
        with path.open("rb") as handle:
            digest = sha256()
            for block in iter(lambda: handle.read(65536), b""):
                digest.update(block)
        result.append({"argv": [str(path), *command[1:]], "sha256": digest.hexdigest()})
    return result


def _recipe_snapshot(row: dict, scope: str) -> tuple[str, list[dict]]:
    payload = {"scope": scope, "recipe": row, "executables": _identity(row["commands"])}
    if row.get("rollback_commands") is not None:
        payload["rollback_executables"] = _identity(row["rollback_commands"])
    digest = sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return digest, payload.get("rollback_executables", []) if row["action"] == "rollback" else payload["executables"]


def recipe_digest(row: dict, scope: str) -> str:
    """Fingerprint a reviewed local recipe and resolved executable bytes, not its dependencies."""
    return _recipe_snapshot(row, scope)[0]


def _write_state(path: Path, document: dict) -> None:
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError("state must be a regular local file")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         prefix=".zs-state-", delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(document, handle, sort_keys=True)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _state(path: Path | None, tool_id: str, payload: dict | None = None) -> dict | None:
    if path is None:
        return None
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError("state must be a regular local file")
    if payload is not None:
        document = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {"schema_version": 1, "tools": {}}
        document["tools"][tool_id] = payload
        _write_state(path, document)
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
    # Reject malformed or unauthorized batches before any subprocess starts.
    for index, row in enumerate(actions):
        if not isinstance(row, dict) or not isinstance(row.get("tool_id"), str) or not row["tool_id"].strip() or row.get("action") not in ACTIONS:
            raise ValueError(f"actions[{index}]: invalid tool_id or action")
        _commands(row.get("commands"))
        if row.get("rollback_commands") is not None:
            _commands(row["rollback_commands"])
        if execute:
            if db is None or not allows(db, row["tool_id"], row["action"], scope):
                raise ValueError(f"actions[{index}]: permission denied")
            digest = recipe_digest(row, scope)
            if not allows(db, row["tool_id"], row["action"], scope, recipe_digest=digest):
                raise ValueError(f"actions[{index}]: permission denied; reviewed recipe digest required")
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
            digest, identities = _recipe_snapshot(row, scope)
            if not allows(db, tool_id, action, scope, recipe_digest=digest):
                raise ValueError(f"{label}: permission denied; recipe changed")
            prior = _state(state, tool_id) if action == "rollback" else None
            fallback = prior.get("rollback_commands") if prior else row.get("rollback_commands")
            if prior and (prior.get("scope_ref") != scope or fallback != row.get("rollback_commands")):
                raise ValueError("rollback state must match approved scope and recipe")
            if action == "rollback" and not fallback:
                raise ValueError("rollback requires explicit rollback_commands")
            for identity in identities:
                command = identity["argv"]
                if not allows(db, tool_id, action, scope, recipe_digest=digest):
                    raise ValueError(f"{label}: permission expired or changed")
                if _identity([command])[0] != identity:
                    raise ValueError(f"{label}: executable changed after review")
                try:
                    completed = subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120, check=False)
                except subprocess.TimeoutExpired as exc:
                    raise ValueError(f"{label}: command timed out") from exc
                entry["exit_codes"].append(completed.returncode)
                if completed.returncode != 0:
                    raise ValueError(f"{label}: command failed (exit {completed.returncode}); inspect local state")
            entry["executed"] = True
            if action == "update":
                _state(state, tool_id, {
                    "schema": 1, "tool_id": tool_id, "scope_ref": scope, "from_version": row.get("from_version"),
                    "to_version": row.get("to_version"), "commands": commands,
                    "rollback_commands": row.get("rollback_commands"),
                    "recorded_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                })
            if prior and state is not None:
                document = json.loads(state.read_text(encoding="utf-8"))
                document["tools"].pop(tool_id, None)
                _write_state(state, document)
        results.append(entry)

    return {"schema_version": 1, "authorization_ref": scope, "results": results,
            "execution": execute, "state_path": str(state) if state else None,
            "plan_digest": sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest(),
            "authorization_granted": False}
