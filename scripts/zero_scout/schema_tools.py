from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .local_input import read_local_yaml

FORBIDDEN_KEYS = {"cookie", "token", "password", "authorization", "secret", "api_key"}
LIST_FIELDS = {"artifacts_removed", "evidence", "evidence_digests", "evidence_ids", "references", "tags"}
TIMESTAMP_FIELDS = {"generated_at", "discovered_at", "started_at", "expires_at", "completed_at", "reported_at"}
INTEGER_FIELDS = {"line": 1, "reproduction_count": 0}


def load_yaml(path: str | Path) -> Any:
    return read_local_yaml(path)


def records(data: dict, key: str) -> list:
    value = data.get(key)
    return value if isinstance(value, list) else []


def parse_timestamp(value: Any) -> datetime | None:
    if not isinstance(value, (str, datetime)):
        return None
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00")) if isinstance(value, str) else value
        return stamp.astimezone(timezone.utc) if stamp.utcoffset() is not None else None
    except (ValueError, OverflowError):
        return None


def inspect_structure(data: Any, forbidden_keys: set[str] = FORBIDDEN_KEYS) -> list[str]:
    errors: list[str] = []
    visiting: set[int] = set()
    checked: set[int] = set()
    forbidden = {key.casefold().replace("-", "_") for key in forbidden_keys}

    def visit(value: Any, path: str, depth: int) -> None:
        if not isinstance(value, (dict, list)):
            return
        identity = id(value)
        if identity in visiting:
            errors.append(f"{path}: cyclic container")
            return
        if depth > 64:
            errors.append(f"{path}: container nesting exceeds 64 levels")
            return
        if identity in checked:
            return
        visiting.add(identity)
        if isinstance(value, dict):
            for key, child in value.items():
                if not isinstance(key, str):
                    errors.append(f"{path}: mapping keys must be strings")
                    continue
                child_path = f"{path}.{key}"
                if key.strip().casefold().replace("-", "_") in forbidden:
                    errors.append(f"{child_path}: forbidden field '{key}'")
                visit(child, child_path, depth + 1)
        else:
            for index, child in enumerate(value):
                visit(child, f"{path}[{index}]", depth + 1)
        visiting.remove(identity)
        checked.add(identity)

    visit(data, "document", 0)
    return errors


def validate_field(label: str, field: str, value: Any) -> list[str]:
    if field in TIMESTAMP_FIELDS:
        valid, expected = parse_timestamp(value) is not None, "a timestamp with a timezone"
    elif field in INTEGER_FIELDS:
        minimum = INTEGER_FIELDS[field]
        valid, expected = type(value) is int and value >= minimum, f"an integer >= {minimum}"
    elif field in LIST_FIELDS:
        valid = isinstance(value, list) and all(isinstance(part, str) and part.strip() for part in value)
        expected = "a list of nonempty strings"
    elif field == "auth_required" or field.startswith("gate_"):
        valid, expected = type(value) is bool, "a boolean"
    else:
        valid, expected = isinstance(value, str) and bool(value.strip()), "a nonempty string"
    return [] if valid else [f"{label}: '{field}' must be {expected}"]


def summarize_by(items: list[Any], *, label: str, group_key: str) -> str:
    counts: dict[str, int] = {}
    for item in items:
        if not isinstance(item, dict):
            continue
        key = str(item.get(group_key, "unknown"))
        counts[key] = counts.get(key, 0) + 1
    parts = [f"{key}={count}" for key, count in sorted(counts.items())]
    return f"{label}={len(items)} " + " ".join(parts)


def validate_collection(
    data: Any,
    schema: dict,
    *,
    item_key: str,
    required_key: str,
    forbidden_keys: set[str] = FORBIDDEN_KEYS,
) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["document must be a mapping"]

    errors.extend(inspect_structure(data, forbidden_keys))
    for field in schema.get("top_level_required") or []:
        if field not in data or data[field] in (None, ""):
            errors.append(f"missing top-level field '{field}'")
        elif field != item_key:
            errors.extend(validate_field("document", field, data[field]))

    items = data.get(item_key)
    if item_key not in data or not isinstance(items, list):
        errors.append(f"'{item_key}' must be a list")
        return errors

    seen: set[str] = set()
    enums = schema.get("enums") or {}
    for index, item in enumerate(items or []):
        label = f"{item_key}[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{label} must be a mapping")
            continue

        required = schema.get(required_key) or []
        optional = schema.get(required_key.replace("required", "optional")) or []
        for field in required:
            if field not in item or item[field] in (None, ""):
                errors.append(f"{label}: missing field '{field}'")

        for field in (*required, *optional):
            if field in item:
                errors.extend(validate_field(label, field, item[field]))

        for key, allowed in enums.items():
            if key in item and item[key] not in allowed:
                errors.append(f"{label}: '{key}' must be one of {allowed}")

        identifier = item.get("id")
        if isinstance(identifier, str):
            if identifier in seen:
                errors.append(f"{label}: duplicate id '{identifier}'")
            seen.add(identifier)

    return errors


def validate_status_requirements(
    data: Any,
    *,
    item_key: str,
    noun: str,
    killed: str = "killed",
    promoted: str = "promoted",
) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return errors
    for index, item in enumerate(records(data, item_key)):
        if not isinstance(item, dict):
            continue
        label = f"{item_key}[{index}]"
        if item.get("status") == killed and not item.get("notes"):
            errors.append(f"{label}: killed {noun} requires a reason in notes")
        if item.get("status") == promoted and not item.get("validation_ref"):
            errors.append(f"{label}: promoted {noun} requires a validation_ref")
    return errors
