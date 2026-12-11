"""Multi-host installer plans executed only through the permission-gated action engine."""
from __future__ import annotations

from .schema_tools import load_yaml
from .tool_actions import apply as apply_actions

HOSTS = ("claude_code", "codex", "opencode", "gemini_cli")
ACTIONS = ("install", "update", "rollback")


def load_plan(path):
    return load_yaml(path)


def build(plan: object, *, db=None, execute: bool = False) -> dict:
    if (not isinstance(plan, dict) or set(plan) != {"schema_version", "authorization_ref", "hosts"}
            or type(plan["schema_version"]) is not int or plan["schema_version"] != 1):
        raise ValueError("installer plan requires schema_version 1, authorization_ref and hosts")
    rows = plan["hosts"]
    if not isinstance(rows, list) or not rows or len(rows) > len(HOSTS):
        raise ValueError("hosts must be a bounded nonempty list")
    results = []
    for index, host in enumerate(rows):
        if not isinstance(host, dict) or host.get("id") not in HOSTS:
            raise ValueError(f"hosts[{index}] has unknown host id")
        actions = host.get("actions")
        if not isinstance(actions, list) or not actions:
            raise ValueError(f"hosts[{index}].actions must be a nonempty list")
        for action in actions:
            if not isinstance(action, dict) or action.get("action") not in ACTIONS:
                raise ValueError(f"hosts[{index}] has unknown action")
            if action.get("tool_id") != host["id"]:
                raise ValueError(f"hosts[{index}]: tool_id must match host id")
        result = apply_actions(
            {"schema_version": 1, "authorization_ref": plan["authorization_ref"], "actions": actions},
            db=db, execute=execute, state=None,
        )
        results.append({"host": host["id"], "actions": result["results"], "executed": execute})
    return {"schema_version": 1, "authorization_ref": plan["authorization_ref"],
            "hosts": results, "execution": execute, "authorization_granted": False}
