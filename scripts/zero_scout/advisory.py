"""Owner-supplied advisory refresh. No network or CVE feed access is built in."""
from __future__ import annotations

from hashlib import sha256
import json

from .schema_tools import load_yaml

MAX = 5000


def refresh(data: object) -> dict:
    if (not isinstance(data, dict) or set(data) != {"schema_version", "advisories"}
            or type(data["schema_version"]) is not int or data["schema_version"] != 1):
        raise ValueError("advisory envelope requires schema_version 1 and advisories")
    rows = data["advisories"]
    if not isinstance(rows, list) or not rows or len(rows) > MAX:
        raise ValueError("advisories must be a bounded nonempty list")
    records, seen = [], set()
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError(f"advisories[{index}] must be a mapping")
        for field in ("id", "cwe", "component", "affected", "fixed", "source_ref"):
            value = row.get(field)
            if not isinstance(value, str) or not value.strip() or len(value) > 512:
                raise ValueError(f"advisories[{index}].{field} must be a bounded string")
        if row["id"] in seen:
            raise ValueError(f"duplicate advisory '{row['id']}'")
        seen.add(row["id"])
        records.append({
            "id": row["id"], "cwe": row["cwe"], "component": row["component"],
            "affected": row["affected"], "fixed": row["fixed"], "source_ref": row["source_ref"],
            "digest": sha256(json.dumps(row, sort_keys=True).encode()).hexdigest(),
        })
    return {"schema_version": 1, "advisories": records, "count": len(records),
            "network_access": False, "authorization_granted": False,
            "status": "owner-advisory-normalized"}


def load(path):
    return load_yaml(path)
