"""Online-capable self-checks and defensive software inventory comparison.

No third-party tool is installed, launched, selected or contacted. Imported BOMs
are supplied by the operator. No external references are resolved.
"""
from __future__ import annotations

from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
import sys

import yaml

from .local_input import StrictLoader
from .tool_review import review_records
from .validate import validate

MAX_BOM_BYTES = 2 * 1024 * 1024
MAX_COMPONENTS = 4096


def doctor() -> dict:
    """Check the running Zero-Scout Python environment, not catalog tools."""
    version = getattr(yaml, "__version__", "")
    # The declared PyYAML floor is 6.0. Accept ordinary final releases only;
    # do not treat unknown/pre-release version formats as supported.
    stable = re.fullmatch(r"(\d+)\.(\d+)(?:\.\d+)?", version)
    yaml_ok = bool(stable and tuple(map(int, stable.groups())) >= (6, 0))
    checks = {
        "python_minimum": sys.version_info >= (3, 12),
        "pyyaml_minimum": yaml_ok,
        "yaml_loader": False,
        "sqlite_transaction": False,
        "repository_integrity": False,
    }
    try:
        checks["yaml_loader"] = yaml.load("test: 1", Loader=StrictLoader) == {"test": 1}
        for invalid in ("key: 1\nkey: 2", "a: &x 1\nb: *x"):
            try:
                yaml.load(invalid, Loader=StrictLoader)
            except ValueError:
                continue
            checks["yaml_loader"] = False
    except (ValueError, yaml.YAMLError):
        pass
    try:
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE check_value (value INTEGER)")
            with db:
                db.execute("INSERT INTO check_value VALUES (1)")
            db.execute("BEGIN")
            db.execute("UPDATE check_value SET value = 2")
            db.rollback()
            checks["sqlite_transaction"] = db.execute("SELECT value FROM check_value").fetchone() == (1,)
    except sqlite3.Error:
        pass
    errors = validate()
    checks["repository_integrity"] = not errors
    return {
        "status": "passed" if all(checks.values()) else "failed",
        "scope": "zero-scout-own-runtime-only",
        "versions": {"python": ".".join(map(str, sys.version_info[:3])),
                     "pyyaml": version, "sqlite": sqlite3.sqlite_version},
        "checks": checks,
        "repository_error_count": len(errors),
        "third_party_tool_health_verified": False,
        "authorization_granted": False,
    }


def diff_reviews(before: object, after: object) -> dict:
    """Compare validated software declarations; never modify installations."""
    a, b = review_records(before), review_records(after)
    left = {row["id"]: row for row in before["records"]}
    right = {row["id"]: row for row in after["records"]}
    changed = []
    for identifier in sorted(left.keys() & right.keys()):
        fields = sorted(key for key in left[identifier] if left[identifier][key] != right[identifier][key])
        if fields:
            changed.append({"id": identifier, "changed_fields": fields})
    return {
        "before_sha256": a["input_sha256"], "after_sha256": b["input_sha256"],
        "added": sorted(right.keys() - left.keys()),
        "removed": sorted(left.keys() - right.keys()),
        "changed": changed,
        "unchanged_count": len(left.keys() & right.keys()) - len(changed),
        "status": "declaration-diff-only",
        "installation_changed": False, "authorization_granted": False,
    }


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError("non-finite JSON number")


def _text(value: object) -> bool:
    return (isinstance(value, str) and 0 < len(value) <= 1024 and
            bool(value.strip()) and not any(ord(c) < 32 or ord(c) == 127 for c in value))


def review_sbom(path: Path) -> dict:
    """Read a bounded flat CycloneDX 1.6/1.7 JSON subset for inventory review.

    This is not a full schema validator, signature verifier or advisory scanner.
    Only aggregate counts and file digest are returned, not component identities.
    """
    if path.is_symlink() or not path.is_file():
        raise ValueError("SBOM must be a local regular file")
    with path.open("rb") as handle:
        raw = handle.read(MAX_BOM_BYTES + 1)
    if len(raw) > MAX_BOM_BYTES:
        raise ValueError("SBOM exceeds 2 MiB")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_keys,
                      parse_constant=_reject_constant)
    if (not isinstance(data, dict) or data.get("bomFormat") != "CycloneDX"
            or data.get("specVersion") not in ("1.6", "1.7")):
        raise ValueError("expected CycloneDX JSON 1.6 or 1.7")
    if any(key in data for key in ("services", "externalReferences", "formulation")):
        raise ValueError("non-flat SBOM features outside supported subset")
    components = data.get("components", [])
    if not isinstance(components, list) or len(components) > MAX_COMPONENTS:
        raise ValueError("invalid component collection")
    metadata = data.get("metadata", {})
    if not isinstance(metadata, dict):
        raise ValueError("invalid SBOM metadata")
    rows = list(components)
    if "component" in metadata:
        rows.append(metadata["component"])
    refs = set()
    unknown_identity = missing_versions = 0
    for row in rows:
        if not isinstance(row, dict) or not _text(row.get("name")):
            raise ValueError("invalid component")
        if "components" in row:
            raise ValueError("nested components outside supported subset")
        if "version" in row and not _text(row["version"]):
            raise ValueError("invalid component version")
        missing_versions += "version" not in row
        identifier = row.get("bom-ref")
        if identifier is None and "bom-ref" not in row:
            unknown_identity += 1
            continue
        if not _text(identifier) or identifier in refs:
            raise ValueError("invalid or duplicate component reference")
        refs.add(identifier)
    dependencies = data.get("dependencies", [])
    if not isinstance(dependencies, list) or len(dependencies) > MAX_COMPONENTS + 1:
        raise ValueError("invalid dependency collection")
    seen = set()
    unresolved = set()
    edges = 0
    explicit_empty = 0
    for row in dependencies:
        if not isinstance(row, dict) or set(row) - {"ref", "dependsOn"}:
            raise ValueError("unsupported dependency fields")
        identifier = row.get("ref")
        if not _text(identifier) or identifier in seen:
            raise ValueError("invalid or duplicate dependency record")
        seen.add(identifier)
        if identifier not in refs:
            unresolved.add(identifier)
        children = row.get("dependsOn")
        if children is None and "dependsOn" not in row:
            continue
        if not isinstance(children, list) or not all(_text(x) for x in children):
            raise ValueError("invalid dependency references")
        if len(children) != len(set(children)):
            raise ValueError("duplicate dependency reference")
        explicit_empty += not children
        edges += len(children)
        unresolved.update(child for child in children if child not in refs)
    return {
        "format": "CycloneDX", "spec_version": data["specVersion"],
        "source_sha256": sha256(raw).hexdigest(),
        "component_records": len(rows), "missing_component_versions": missing_versions,
        "components_without_ref": unknown_identity,
        "dependency_records": len(seen), "declared_edges": edges,
        "explicit_empty_dependency_lists": explicit_empty,
        "component_refs_without_dependency_record": len(refs - seen),
        "unresolved_reference_count": len(unresolved),
        "status": "inventory-subset-reviewed",
        "full_schema_validated": False, "inventory_complete_verified": False,
        "publisher_authenticated": False, "vulnerability_assessment_performed": False,
        "authorization_granted": False,
    }
