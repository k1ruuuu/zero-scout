"""Online-capable classification of review records. No target or tool execution."""
from __future__ import annotations

from .validate import load_yaml_file

REGISTRY_PATH = "references/taxonomy/CLASS-REGISTRY.yaml"
ALIASES_PATH = "references/taxonomy/CLASS-ALIASES.yaml"


def normalize_label(value: str) -> str:
    return " ".join(value.strip().casefold().split())


def classification_index() -> dict[str, str]:
    registry = load_yaml_file(REGISTRY_PATH)
    aliases = load_yaml_file(ALIASES_PATH)
    if type(registry.get("schema_version")) is not int or registry["schema_version"] != 1:
        raise ValueError("unsupported class registry schema")
    if type(aliases.get("schema_version")) is not int or aliases["schema_version"] != 1:
        raise ValueError("unsupported class alias schema")
    rows = registry.get("registry")
    if not isinstance(rows, list):
        raise ValueError("class registry must contain a list")
    ids: set[str] = set()
    index: dict[str, str] = {}

    def add(label: str, identifier: str):
        if not isinstance(label, str) or not label.strip():
            raise ValueError("invalid class label")
        key = normalize_label(label)
        if key in index and index[key] != identifier:
            raise ValueError(f"ambiguous class alias: {label}")
        index[key] = identifier

    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("invalid class registry entry")
        identifier = row.get("id")
        if not isinstance(identifier, str) or not identifier.startswith("CL-") or identifier in ids:
            raise ValueError("invalid or duplicate class ID")
        ids.add(identifier)
        add(identifier, identifier)
        for alias in row.get("aliases", []):
            add(alias, identifier)
    mapping = aliases.get("aliases")
    if not isinstance(mapping, dict):
        raise ValueError("class aliases must be a mapping")
    for alias, identifier in mapping.items():
        if not isinstance(identifier, str) or identifier not in ids:
            raise ValueError("class alias references an unknown class")
        add(alias, identifier)
    return index


def resolve_class(value, index=None) -> str | None:
    if not isinstance(value, str) or not value.strip():
        return None
    index = classification_index() if index is None else index
    return index.get(normalize_label(value))


def validate_candidate_classes(data: dict) -> list[str]:
    index = classification_index()
    records = data.get("candidates")
    if not isinstance(records, list):
        return []
    errors = []
    for i, record in enumerate(records):
        if not isinstance(record, dict) or "class" not in record:
            continue
        identifier = resolve_class(record["class"], index)
        if identifier is None or identifier == "CL-NDAY":
            errors.append(f"candidates[{i}]: class must resolve to a registered vulnerability class (not publication status)")
        elif identifier == "CL-UNCLASSIFIED" and record.get("status") not in ("hypothesis", "killed"):
            errors.append(f"candidates[{i}]: unclassified observation requires human classification before promotion")
    return errors
