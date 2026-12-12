"""Online-capable review of operator-supplied software assurance records.

No installation, tool invocation, target input, network or recommendation engine.
A structurally valid record is not independent verification or an authorization.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
from collections import Counter
from datetime import datetime, timezone

from .manifest import ROOT
from .tool_inventory import load_catalog, validate_catalog

STATES = ("documented", "unknown", "conflict")
FIELDS = {"id", "release", "platform", "architecture", "reviewed_at", "source_ref",
          "license_ref", "provenance_ref", "compatibility", "dependencies", "health",
          "change_review"}


def environment_details() -> dict:
    """Local observations only; physical memory may differ from usable limits."""
    distro = None
    if platform.system() == "Linux":
        try:
            info = platform.freedesktop_os_release()
            distro = {key: info.get(key) for key in ("ID", "VERSION_ID")}
        except (OSError, ValueError):
            pass
    memory = None
    try:
        pages, size = os.sysconf("SC_PHYS_PAGES"), os.sysconf("SC_PAGE_SIZE")
        if pages > 0 and size > 0:
            memory = pages * size
    except (AttributeError, OSError, ValueError):
        pass
    try:
        free = shutil.disk_usage(ROOT).free
    except OSError:
        free = None
    return {
        "os": platform.system(),
        "architecture": platform.machine(),
        "python": platform.python_version(),
        "distro": distro,
        "physical_memory_bytes": memory,
        "repository_volume_free_bytes": free,
        "logical_cpu_count": os.cpu_count(),
        "scope": "local-observation-only",
        "compatibility": "not-verified",
    }


def _text(value: object) -> bool:
    return isinstance(value, str) and 0 < len(value) <= 512 and bool(value.strip()) and not any(ord(c) < 32 or ord(c) == 127 for c in value)


def _timestamp(value: object) -> bool:
    if not _text(value):
        return False
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt.utcoffset() is not None
    except (ValueError, OverflowError):
        return False


def review_records(data: object, catalog: dict | None = None) -> dict:
    """Summarize supplied declarations, not the machine's installed software."""
    catalog = load_catalog() if catalog is None else catalog
    errors = validate_catalog(catalog)
    if errors:
        raise ValueError("invalid tool catalog")
    if (not isinstance(data, dict) or set(data) != {"schema_version", "records"} or
            type(data.get("schema_version")) is not int or data["schema_version"] != 1):
        raise ValueError("invalid software review envelope")
    rows = data["records"]
    if not isinstance(rows, list) or len(rows) > len(catalog["tools"]):
        raise ValueError("invalid review record collection")
    ids = {r["id"] for r in catalog["tools"]}
    seen = set()
    counts = {field: Counter({state: 0 for state in STATES})
              for field in ("compatibility", "dependencies", "health", "change_review")}
    for i, row in enumerate(rows):
        label = f"records[{i}]"
        if not isinstance(row, dict) or set(row) != FIELDS:
            raise ValueError(f"{label}: missing or unsupported fields")
        if not all(_text(v) for v in row.values()):
            raise ValueError(f"{label}: expected bounded nonempty text")
        if row["id"] not in ids or row["id"] in seen:
            raise ValueError(f"{label}: unknown or duplicate tool id")
        seen.add(row["id"])
        if not _timestamp(row["reviewed_at"]):
            raise ValueError(f"{label}: review timestamp must include timezone")
        for field in counts:
            if row[field] not in STATES:
                raise ValueError(f"{label}: invalid {field} declaration")
            counts[field][row[field]] += 1
    digest = hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")).hexdigest()
    return {
        "schema_version": 1,
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "input_sha256": digest,
        "catalog_size": len(ids),
        "records_reviewed": len(seen),
        "records_not_supplied": len(ids) - len(seen),
        "declaration_counts": {field: dict(values) for field, values in counts.items()},
        "record_status": "structure-checked-operator-declarations-only",
        "independent_verification": False,
        "authorization_granted": False,
        "execution": "not-integrated",
    }
