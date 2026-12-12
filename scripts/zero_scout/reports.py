"""Disclosed report corpus normalization and operator-supplied harvesting plans."""
from __future__ import annotations

from hashlib import sha256
import json

from .schema_tools import load_yaml
from .tool_actions import apply as apply_actions

DISPOSITIONS = ("actual-vulnerability", "expected-behavior", "configuration-issue",
                "scanner-false-positive", "insufficient-evidence", "duplicate-root-cause")
MAX = 5000


def ingest(data: object) -> dict:
    if (not isinstance(data, dict) or set(data) != {"schema_version", "reports"}
            or type(data["schema_version"]) is not int or data["schema_version"] != 1):
        raise ValueError("report envelope requires schema_version 1 and reports")
    rows = data["reports"]
    if not isinstance(rows, list) or not rows or len(rows) > MAX:
        raise ValueError("reports must be a bounded nonempty list")
    cases, seen = [], set()
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError(f"reports[{index}] must be a mapping")
        for field in ("id", "policy", "observation", "disposition", "source_ref"):
            value = row.get(field)
            if not isinstance(value, str) or not value.strip() or len(value) > 4096:
                raise ValueError(f"reports[{index}].{field} must be a bounded string")
        if row["disposition"] not in DISPOSITIONS:
            raise ValueError(f"reports[{index}]: invalid disposition")
        if row["id"] in seen:
            raise ValueError(f"reports[{index}]: duplicate id")
        seen.add(row["id"])
        cases.append({
            "id": row["id"], "policy": row["policy"], "observation": row["observation"],
            "provenance": "disclosed", "source_ref": row["source_ref"],
            "expected_disposition": row["disposition"],
        })
    return {"schema_version": 1, "cases": cases, "count": len(cases),
            "source_digest": sha256(json.dumps(data, sort_keys=True).encode()).hexdigest(),
            "status": "disclosed-corpus-normalized", "network_access": False,
            "authorization_granted": False}


def harvest(plan: object, *, db=None, execute: bool = False) -> dict:
    if (not isinstance(plan, dict) or set(plan) != {"schema_version", "authorization_ref", "actions"}
            or type(plan["schema_version"]) is not int or plan["schema_version"] != 1):
        raise ValueError("harvest plan requires schema_version 1, authorization_ref and actions")
    actions = plan["actions"]
    if not isinstance(actions, list) or not actions:
        raise ValueError("actions must be a nonempty list")
    for row in actions:
        if not isinstance(row, dict) or row.get("action") != "harvest":
            raise ValueError("harvest plan accepts only harvest actions")
    result = apply_actions(plan, db=db, execute=execute, state=None)
    return {"schema_version": 1, "harvest": result["results"], "execution": execute,
            "source_digest": sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest(),
            "authorization_granted": False}


def load(path):
    return load_yaml(path)
