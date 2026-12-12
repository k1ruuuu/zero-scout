"""Inspect local recipes against a dry-run plan; phase gates are not executable."""
from __future__ import annotations

from .dispatch import build_plan
from .tool_actions import apply as apply_actions
from .schema_tools import load_yaml


def load_request(path):
    return load_yaml(path)


def execute(request: object, actions: dict, *, db=None, run: bool = False) -> dict:
    plan = build_plan(request)
    steps = []
    if run:
        for edge in plan["path"]:
            key = edge["via"] or edge["to"]
            recipe = actions.get(key)
            if not isinstance(recipe, dict):
                raise ValueError(f"missing recipe for {key}")
            if recipe.get("authorization_ref") != plan["authorization_ref"]:
                raise ValueError(f"recipe scope mismatch for {key}")
        raise ValueError("workflow execution disabled: phase conditions are not runtime-verified")
    for edge in plan["path"]:
        key = edge["via"] or edge["to"]
        recipe = actions.get(key)
        if not isinstance(recipe, dict):
            steps.append({"phase": edge["to"], "status": "no-recipe", "executed": False})
            continue
        result = apply_actions(recipe, db=db, execute=False, state=None)
        steps.append({"phase": edge["to"], "key": key, "results": result["results"],
                      "executed": False})
    return {"schema_version": 1, "plan": plan, "steps": steps,
            "execution": False, "authorization_granted": False,
            "phase_gates_verified": False, "status": "dry-run-with-recipes"}
