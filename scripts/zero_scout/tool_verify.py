"""Online-capable verification of owner-supplied software release declarations.

No network request, installation, tool execution or catalog mutation occurs. A verified
record means the supplied declaration is structurally complete and internally consistent;
it is not independent proof of publisher identity or safety.
"""
from __future__ import annotations

from datetime import datetime
import re

from .schema_tools import load_yaml
from .tool_inventory import load_catalog, validate_catalog

DIGEST = re.compile(r"[a-f0-9]{64}")


def verify_release_declarations(data: object) -> dict:
    catalog = load_catalog()
    if validate_catalog(catalog):
        raise ValueError("invalid tool catalog")
    known = {row["id"] for row in catalog["tools"]}
    if not isinstance(data, dict) or set(data) != {"schema_version", "records"}:
        raise ValueError("release envelope requires schema_version and records")
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("unsupported release envelope version")
    records = data["records"]
    if not isinstance(records, list) or not records or len(records) > len(known):
        raise ValueError("records must be a nonempty bounded list")

    errors: list[str] = []
    verified: list[str] = []
    seen: set[str] = set()
    for index, row in enumerate(records):
        label = f"records[{index}]"
        before = len(errors)
        if not isinstance(row, dict):
            errors.append(f"{label}: record must be a mapping")
            continue
        if set(row) != {"id", "release", "platform", "architecture", "source_ref", "license_ref", "reviewer", "digest", "reviewed_at"}:
            errors.append(f"{label}: missing or unsupported fields")
        identifier = row.get("id")
        if not isinstance(identifier, str) or identifier not in known:
            errors.append(f"{label}: id is not in the catalog")
            continue
        if identifier in seen:
            errors.append(f"{label}: duplicate tool id '{identifier}'")
        seen.add(identifier)
        for field in ("release", "platform", "architecture", "source_ref", "license_ref", "reviewer"):
            value = row.get(field)
            if not isinstance(value, str) or not value.strip() or len(value) > 512 or any(ord(c) < 32 or ord(c) == 127 for c in value):
                errors.append(f"{label}: '{field}' must be a short nonempty string")
        digest = row.get("digest")
        if not isinstance(digest, str) or not DIGEST.fullmatch(digest):
            errors.append(f"{label}: digest must be a lowercase SHA-256 value")
        stamp = row.get("reviewed_at")
        if not isinstance(stamp, str):
            errors.append(f"{label}: reviewed_at must be a timezone-aware timestamp")
        else:
            try:
                parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
                if parsed.utcoffset() is None:
                    raise ValueError
            except (ValueError, OverflowError):
                errors.append(f"{label}: reviewed_at must be a timezone-aware timestamp")
        if len(errors) == before:
            verified.append(identifier)

    return {
        "schema_version": 1,
        "verified_ids": sorted(verified) if not errors else [],
        "error_count": len(errors),
        "errors": errors,
        "status": "owner-declaration-checked" if not errors else "rejected",
        "installation_changed": False,
        "network_access": False,
        "authorization_granted": False,
    }


def load_declarations(path):
    return load_yaml(path)
