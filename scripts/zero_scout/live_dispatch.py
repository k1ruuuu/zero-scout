"""Plan phases and execute read-only evidence review; no external phase actions."""
from __future__ import annotations

from pathlib import Path

from .dispatch import build_plan
from .review import review_bundle
from .tool_actions import apply as apply_actions
from .schema_tools import load_yaml


def load_request(path):
    return load_yaml(path)


def execute(request: object, actions: dict, *, db=None, run: bool = False, root: Path | None = None) -> dict:
    plan = build_plan(request)
    steps = []
    if run and isinstance(actions, dict) and "local_review" in actions:
        if set(actions) != {"schema_version", "authorization_ref", "local_review"} or type(actions["schema_version"]) is not int or actions["schema_version"] != 1:
            raise ValueError("local review requires schema_version 1, authorization_ref and local_review")
        if actions["authorization_ref"] != plan["authorization_ref"]:
            raise ValueError("local review scope mismatch")
        bundle = actions["local_review"]
        if not isinstance(bundle, dict) or not isinstance(bundle.get("documents"), dict) or not bundle["documents"]:
            raise ValueError("local review requires a nonempty document collection")
        for document in bundle["documents"].values():
            if isinstance(document, dict) and "authorization_ref" in document and document["authorization_ref"] != plan["authorization_ref"]:
                raise ValueError("local review document scope mismatch")
        if root is None:
            raise ValueError("local review requires an explicit artifact directory")
        normalized, artifacts = review_bundle(bundle, root)
        return {
            "schema_version": 1, "plan": plan,
            "status": "local-review-completed", "execution": True,
            "phase_gates_verified": False, "authorization_granted": False,
            "targets_contacted": [], "tools_invoked": [],
            "steps": [{"operation": "local-evidence-review", "status": "passed",
                       "document_collections": len(normalized["documents"]),
                       "evidence_count": len(normalized["evidence"]),
                       "review_count": len(normalized["reviews"]),
                       "unique_artifact_count": len(artifacts)}],
        }
    if run:
        for edge in plan["path"]:
            key = edge["via"] or edge["to"]
            recipe = actions.get(key)
            if not isinstance(recipe, dict):
                raise ValueError(f"missing recipe for {key}")
            if recipe.get("authorization_ref") != plan["authorization_ref"]:
                raise ValueError(f"recipe scope mismatch for {key}")
        raise ValueError("external workflow execution unavailable: phase conditions are not runtime-verified")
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
