"""Verify explicitly supplied, local documentation/evidence manifests.

This module never downloads, installs, runs or selects third-party tools.
It accepts a trusted local directory; it is not a sandbox for hostile filesystems.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
import re

from .review import artifact_bytes, MAX_BUNDLE_SIZE
from .schema_tools import parse_timestamp

FIELDS = {"id", "kind", "path", "sha256", "source_ref", "license_ref", "revision"}
KINDS = {"documentation", "license", "provenance", "synthetic-fixture", "review-record"}
SAFE_ID = re.compile(r"[a-z0-9][a-z0-9-]{0,79}")
DIGEST = re.compile(r"[a-f0-9]{64}")


def verify_resources(data: object, root: Path) -> dict:
    if (not isinstance(data, dict) or set(data) != {"schema_version", "reviewed_at", "resources"}
            or type(data.get("schema_version")) is not int or data["schema_version"] != 1):
        raise ValueError("invalid local resource manifest")
    if parse_timestamp(data["reviewed_at"]) is None:
        raise ValueError("reviewed_at requires timezone")
    rows = data["resources"]
    if not isinstance(rows, list) or len(rows) > 256:
        raise ValueError("invalid resource collection")
    root = root.resolve(strict=True)
    seen, paths, results = set(), set(), []
    total = 0
    for index, row in enumerate(rows):
        if not isinstance(row, dict) or set(row) != FIELDS:
            raise ValueError(f"resources[{index}]: missing or unexpected fields")
        if not all(isinstance(v, str) and 0 < len(v) <= 512 and v == v.strip()
                   and not any(ord(c) < 32 or ord(c) == 127 for c in v) for v in row.values()):
            raise ValueError(f"resources[{index}]: invalid text")
        identifier = row["id"]
        if not SAFE_ID.fullmatch(identifier) or identifier in seen:
            raise ValueError("invalid or duplicate resource id")
        seen.add(identifier)
        if row["kind"] not in KINDS or not DIGEST.fullmatch(row["sha256"]):
            raise ValueError(f"{identifier}: invalid resource kind or digest")
        relative = Path(row["path"])
        if (relative.is_absolute() or ".." in relative.parts or not relative.parts
                or "\\" in row["path"] or ":" in row["path"]):
            raise ValueError(f"{identifier}: invalid local relative path")
        path = root / relative
        resolved = path.resolve(strict=True)
        if not resolved.is_relative_to(root) or resolved in paths:
            raise ValueError(f"{identifier}: outside root or duplicate path")
        paths.add(resolved)
        # Read using existing bounded local evidence helper. No file content is emitted.
        content = artifact_bytes(root, row["path"])
        total += len(content)
        if total > MAX_BUNDLE_SIZE:
            raise ValueError("resource bundle exceeds 32 MiB")
        if hashlib.sha256(content).hexdigest() != row["sha256"]:
            raise ValueError(f"{identifier}: digest mismatch")
        results.append({"id": identifier, "kind": row["kind"], "bytes": len(content),
                        "sha256": row["sha256"], "status": "matches-declared-digest"})
    return {"resources": results, "count": len(results), "bytes": total,
            "status": "local-content-check-only",
            "publisher_authenticated": False, "authorization_granted": False,
            "execution": "not-integrated"}
