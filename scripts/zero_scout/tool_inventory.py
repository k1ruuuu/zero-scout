"""Read-only local inventory. No tool invocation, provisioning or target operations."""
from __future__ import annotations

import json
import platform
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

from .manifest import ROOT

CATALOG = ROOT / "tools" / "catalog.json"
ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
INTERFACES = {"cli", "gui", "gui-mcp", "service", "library", "collection", "subcommand", "compiler-feature"}
EXPECTED_CATEGORIES = {
    "network-security", "web-security", "web-discovery", "source-code-audit",
    "sql-security", "android-security", "ios-security", "binary-analysis",
    "iot-firmware", "cloud-security", "container-security", "supply-chain",
    "secret-detection", "dependency-audit", "cryptography", "race-condition-analysis",
    "business-logic-analysis", "api-security", "digital-forensics", "reporting",
}


def load_catalog() -> dict:
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def validate_catalog(data: object) -> list[str]:
    if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        return ["unsupported tool catalog schema"]
    if type(data.get("minimum_per_category")) is not int or data["minimum_per_category"] != 5:
        return ["expected minimum of five tools per category"]
    categories, tools = data.get("categories"), data.get("tools")
    if not isinstance(categories, list) or not all(isinstance(x, str) for x in categories):
        return ["invalid categories"]
    if set(categories) != EXPECTED_CATEGORIES or len(categories) != len(EXPECTED_CATEGORIES):
        return ["incorrect or duplicate categories"]
    if not isinstance(tools, list):
        return ["tools must be a list"]
    errors = []
    counts = Counter()
    seen = set()
    for i, row in enumerate(tools):
        label = f"tools[{i}]"
        if not isinstance(row, dict):
            errors.append(f"{label}: expected mapping")
            continue
        identifier = row.get("id")
        if not isinstance(identifier, str) or not ID.fullmatch(identifier) or identifier in seen:
            errors.append(f"{label}: invalid or duplicate id")
            continue
        seen.add(identifier)
        for field in ("name", "purpose"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                errors.append(f"{label}: invalid {field}")
        if not isinstance(row.get("interface"), str) or row["interface"] not in INTERFACES:
            errors.append(f"{label}: invalid interface")
        hint = row.get("executable_hint")
        if hint is not None and (not isinstance(hint, str) or not ID.fullmatch(hint)):
            errors.append(f"{label}: executable hint must be a simple name")
        memberships = row.get("categories")
        if (not isinstance(memberships, list) or not memberships or
                not all(isinstance(x, str) and x in EXPECTED_CATEGORIES for x in memberships)):
            errors.append(f"{label}: invalid category membership")
        elif len(set(memberships)) != len(memberships):
            errors.append(f"{label}: duplicate category membership")
        else:
            counts.update(memberships)
        if (row.get("review_status") != "unverified" or row.get("installation") != "manual-review-only"
                or row.get("execution") != "not-integrated"):
            errors.append(f"{label}: catalog must not imply runtime approval")
        for field in ("version", "license"):
            if field not in row or row[field] is not None:
                errors.append(f"{label}: {field} must remain unknown until verified")
        for field in ("platforms", "architectures", "dependencies"):
            if row.get(field) != []:
                errors.append(f"{label}: {field} must remain empty until verified")
        source = row.get("source")
        if source is not None and (not isinstance(source, str) or not source.startswith("https://")):
            errors.append(f"{label}: source must be HTTPS or unknown")
        allowed = {"id", "name", "interface", "purpose", "executable_hint", "categories",
                   "review_status", "version", "license", "platforms", "architectures",
                   "dependencies", "source", "installation", "execution"}
        if set(row) != allowed:
            errors.append(f"{label}: unsupported or missing fields")
    for category in categories:
        if counts[category] < 5:
            errors.append(f"{category}: fewer than five entries")
    return errors


def environment() -> dict:
    return {
        "os": platform.system(),
        "architecture": platform.machine(),
        "python": platform.python_version(),
        "python_platform": sys.platform,
        "compatibility": "not-verified",
    }


def inventory(data: dict | None = None) -> dict:
    data = load_catalog() if data is None else data
    errors = validate_catalog(data)
    if errors:
        raise ValueError("; ".join(errors))
    entries = []
    for row in data["tools"]:
        hint = row["executable_hint"]
        # A PATH hit is not identity, installation health, compatibility or authorization.
        state = "manual-review-required" if hint is None else (
            "path-entry-found-unverified" if shutil.which(hint) else "not-found-on-path"
        )
        entries.append({"id": row["id"], "name": row["name"], "presence": state})
    return {"environment": environment(), "tools": entries,
            "scope": "local-inventory-only", "execution": "not-integrated"}
