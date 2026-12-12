"""Online-capable candidate generation from a surface map; target calls stay operator-supplied."""
from __future__ import annotations

from .schema_tools import load_yaml

RULES = {
    "path": ("CL-API", "authorization"),
    "api_route": ("CL-API", "authorization"),
    "parameter": ("CL-AUTHZ-OBJECT", "authorization"),
    "http_method": ("CL-API", "integrity"),
    "role": ("CL-AUTHZ-FUNCTION", "authorization"),
    "host": ("CL-CLOUD", "integrity"),
    "port": ("CL-CLOUD", "integrity"),
    "service": ("CL-CLOUD", "integrity"),
    "mobile_surface": ("CL-AUTH-SESSION", "authorization"),
    "iot_surface": ("CL-CLOUD", "integrity"),
    "websocket": ("CL-API", "authorization"),
    "file": ("CL-SUPPLY", "integrity"),
}


def generate(document: object) -> dict:
    if not isinstance(document, dict) or "surfaces" not in document:
        raise ValueError("hunt input requires a surface document")
    rows = document.get("surfaces")
    if not isinstance(rows, list) or not rows or len(rows) > 2000:
        raise ValueError("surfaces must be a bounded nonempty list")
    candidates = []
    seen = set()
    for index, row in enumerate(rows):
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise ValueError(f"surfaces[{index}] requires an id")
        kind = row.get("type")
        if kind not in RULES:
            continue
        class_id, boundary = RULES[kind]
        identifier = f"H{index + 1:04d}"
        if identifier in seen:
            continue
        seen.add(identifier)
        candidates.append({
            "id": identifier,
            "surface_id": row["id"],
            "class": class_id,
            "boundary": boundary,
            "hypothesis": f"Surface {row['id']} of type {kind} may cross {boundary}",
            "status": "hypothesis",
            "confidence": "weak",
            "observed_evidence": "Generated from supplied surface metadata only",
            "next_action": "Validate class with a registered playbook before probing",
        })
    return {"schema_version": 1, "candidates": candidates, "count": len(candidates),
            "status": "online-hypothesis-generation", "targets_contacted": [],
            "authorization_granted": False}


def load(path):
    return load_yaml(path)
