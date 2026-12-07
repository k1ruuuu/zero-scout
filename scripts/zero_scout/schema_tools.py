from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

FORBIDDEN_KEYS = {"cookie", "session_cookie", "set_cookie", "token", "access_token", "refresh_token", "password", "authorization", "secret", "api_key", "client_secret", "private_key"}


def load_yaml(path: str | Path) -> Any:
    with Path(path).open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def summarize_by(items: list[Any], *, label: str, group_key: str) -> str:
    counts: dict[str, int] = {}
    for item in items:
        if not isinstance(item, dict):
            continue
        key = str(item.get(group_key, "unknown"))
        counts[key] = counts.get(key, 0) + 1
    parts = [f"{key}={count}" for key, count in sorted(counts.items())]
    return f"{label}={len(items)} " + " ".join(parts)


def _normalized_key(value: Any) -> str:
    return re.sub(r"[^a-z0-9]", "", str(value).casefold())


def _find_forbidden_keys(value: Any, path: str, forbidden: set[str]) -> list[str]:
    errors: list[str] = []
    if isinstance(value, dict):
        for key, child in value.items():
            child_path = f"{path}.{key}" if path else str(key)
            if _normalized_key(key) in forbidden:
                errors.append(f"{child_path}: forbidden field '{key}'")
            errors.extend(_find_forbidden_keys(child, child_path, forbidden))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            errors.extend(_find_forbidden_keys(child, f"{path}[{index}]", forbidden))
    return errors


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

    for field in schema.get("top_level_required") or []:
        if field not in data or data[field] in (None, ""):
            errors.append(f"missing top-level field '{field}'")

    items = data.get(item_key)
    if items is not None and not isinstance(items, list):
        errors.append(f"'{item_key}' must be a list")
        return errors

    seen: set[str | int] = set()
    enums = schema.get("enums") or {}
    normalized_forbidden = {_normalized_key(key) for key in forbidden_keys}
    errors.extend(_find_forbidden_keys(data, "", normalized_forbidden))
    for index, item in enumerate(items or []):
        label = f"{item_key}[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{label} must be a mapping")
            continue

        for field in schema.get(required_key) or []:
            if field not in item or item[field] in (None, ""):
                errors.append(f"{label}: missing field '{field}'")

        for key, allowed in enums.items():
            if key not in item:
                continue
            value = item[key]
            invalid = [part for part in value if part not in allowed] if isinstance(value, list) else ([] if value in allowed else [value])
            if invalid:
                errors.append(f"{label}: '{key}' contains unsupported value(s) {invalid}; allowed: {allowed}")

        identifier = item.get("id")
        if identifier is not None:
            if not isinstance(identifier, (str, int)):
                errors.append(f"{label}: id must be a string or integer")
            elif identifier in seen:
                errors.append(f"{label}: duplicate id '{identifier}'")
            else:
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
    for index, item in enumerate(data.get(item_key) or []):
        if not isinstance(item, dict):
            continue
        label = f"{item_key}[{index}]"
        if item.get("status") == killed and not item.get("notes"):
            errors.append(f"{label}: killed {noun} requires a reason in notes")
        if item.get("status") == promoted and not item.get("validation_ref"):
            errors.append(f"{label}: promoted {noun} requires a validation_ref")
    return errors
