"""Normalize owner-supplied scanner output into the canonical finding shape."""
from __future__ import annotations

import json
from pathlib import Path

from .findings import schema, validate_findings

MAX_BYTES = 2 * 1024 * 1024


def normalize(source: object, mapping: dict) -> dict:
    if not isinstance(mapping, dict) or type(mapping.get("schema_version")) is not int or mapping["schema_version"] != 1:
        raise ValueError("mapping requires schema_version 1")
    fields = mapping.get("fields")
    if not isinstance(fields, dict) or not fields:
        raise ValueError("mapping.fields must be a nonempty object")
    allowed = set(schema()["required"]) | set(schema().get("optional", []))
    if not set(fields).issubset(allowed):
        raise ValueError("mapping contains unsupported finding fields")
    rows = source.get("findings") if isinstance(source, dict) else None
    if not isinstance(rows, list) or not rows or len(rows) > 2000:
        raise ValueError("source requires a bounded findings list")
    normalized = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("finding rows must be mappings")
        finding = {}
        for target, origin in fields.items():
            if not isinstance(origin, str):
                raise ValueError("mapping values must be source field names")
            value = row.get(origin)
            if value is not None:
                finding[target] = value
        if finding.get("status") != "candidate" or finding.get("confidence") == "confirmed":
            raise ValueError("imported observations must be unconfirmed candidates")
        finding.setdefault("evidence", [])
        normalized.append(finding)
    errors = validate_findings({"findings": normalized})
    if errors:
        raise ValueError("; ".join(errors))
    return {"schema_version": 1, "findings": normalized, "count": len(normalized),
            "status": "normalized-to-finding-schema", "authorization_granted": False}


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError("non-finite JSON number")


def load_json(path: str | Path) -> object:
    path = Path(path)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("source must be a bounded regular file")
    with path.open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("source exceeds size limit")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_keys, parse_constant=_reject_constant)
