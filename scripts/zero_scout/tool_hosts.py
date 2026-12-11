"""Host discovery smoke checks configured by the operator. No model reasoning is claimed."""
from __future__ import annotations

import subprocess

from .schema_tools import load_yaml
from .tool_permissions import allows


def load_config(path):
    return load_yaml(path)


def check_hosts(config: object, *, db=None, scope: str) -> dict:
    if (not isinstance(config, dict) or type(config.get("schema_version")) is not int
            or config["schema_version"] != 1 or not isinstance(config.get("hosts"), list)):
        raise ValueError("host config requires schema_version 1 and hosts")
    if not isinstance(scope, str) or not scope.strip():
        raise ValueError("scope is required")
    results = []
    for index, row in enumerate(config["hosts"]):
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise ValueError(f"hosts[{index}] requires an id")
        command = row.get("command")
        expected = row.get("expected")
        if (not isinstance(command, list) or not command
                or any(not isinstance(part, str) or not part for part in command)
                or not isinstance(expected, str) or not expected):
            raise ValueError(f"hosts[{index}] requires command and expected strings")
        permitted = db is not None and allows(db, row["id"], "host-check", scope)
        if not permitted:
            results.append({"host": row["id"], "status": "permission-denied", "discovered": False})
            continue
        completed = subprocess.run(command, capture_output=True, text=True, check=False, timeout=30)
        results.append({"host": row["id"], "status": "checked", "exit_code": completed.returncode,
                        "discovered": expected in completed.stdout})
    return {"schema_version": 1, "results": results,
            "authorization_granted": False, "model_reasoning_verified": False}
