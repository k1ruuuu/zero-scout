from __future__ import annotations

from pathlib import Path
from typing import Any

from .documents import VALIDATORS
from .schema_tools import load_yaml, records

NODE_TYPES = {
    "assets": "asset",
    "candidates": "candidate",
    "correlations": "correlation",
    "findings": "finding",
    "leads": "source-lead",
    "surfaces": "surface",
    "validations": "validation",
}


def load_bundle(path: str | Path) -> Any:
    return load_yaml(path)


def _payload(documents: dict, name: str) -> Any:
    payload = documents.get(name)
    if payload is None:
        return None
    if name == "findings" and isinstance(payload, dict) and "findings" not in payload:
        return {"findings": [payload]}
    return payload


def _items(documents: dict, name: str) -> list[Any]:
    payload = _payload(documents, name)
    return records(payload, name) if isinstance(payload, dict) else []


def _node_type(name: str, record: dict) -> str:
    if name == "surfaces" and record.get("type") == "role":
        return "identity"
    return NODE_TYPES[name]


def _edges(documents: dict) -> set[tuple[str, str, str]]:
    result: set[tuple[str, str, str]] = set()
    for name in NODE_TYPES:
        for record in _items(documents, name):
            if not isinstance(record, dict) or not isinstance(record.get("id"), str):
                continue
            identifier = record["id"]
            if name == "surfaces" and record.get("asset_id"):
                result.add((record["asset_id"], identifier, "exposes"))
            if name == "candidates" and record.get("surface_id"):
                result.add((record["surface_id"], identifier, "hypothesis_for"))
            if name == "correlations":
                for field in ("candidate_ref", "lead_ref"):
                    if record.get(field):
                        result.add((record[field], identifier, "correlated_with"))
            if name == "validations":
                if record.get("candidate_ref"):
                    result.add((record["candidate_ref"], identifier, "tested_by"))
                if record.get("finding_ref"):
                    result.add((identifier, record["finding_ref"], "produced"))
    return result


def validate_graph(documents: Any) -> list[str]:
    if not isinstance(documents, dict):
        return ["graph bundle must be a mapping"]

    errors: list[str] = []
    unknown = set(documents) - set(VALIDATORS)
    if unknown:
        errors.append(f"graph bundle contains unknown document types: {sorted(unknown)}")

    node_types: dict[str, set[str]] = {}
    node_ids: set[str] = set()
    for name, (_, _, validator, _) in VALIDATORS.items():
        if name not in documents:
            continue
        for error in validator(documents[name]):
            errors.append(f"{name}: {error}")
        seen: set[str] = set()
        for record in _items(documents, name):
            if not isinstance(record, dict):
                errors.append(f"{name}: entries must be mappings")
                continue
            identifier = record.get("id")
            if not isinstance(identifier, str) or not identifier.strip():
                errors.append(f"{name}: entry requires a nonempty string id")
                continue
            if identifier in seen:
                errors.append(f"{name}: duplicate id '{identifier}'")
            seen.add(identifier)
            if name not in NODE_TYPES:
                continue
            kind = _node_type(name, record)
            node_types.setdefault(identifier, set()).add(kind)
            node_ids.add(identifier)

    for identifier, kinds in sorted(node_types.items()):
        if len(kinds) > 1:
            errors.append(f"graph node id '{identifier}' is ambiguous across types {sorted(kinds)}")

    if errors:
        return errors
    edge_types = {
        "exposes": ({"asset"}, {"surface", "identity"}),
        "hypothesis_for": ({"surface", "identity"}, {"candidate"}),
        "correlated_with": ({"candidate", "source-lead"}, {"correlation"}),
        "tested_by": ({"candidate"}, {"validation"}),
        "produced": ({"validation"}, {"finding"}),
    }
    for source, target, kind in sorted(_edges(documents)):
        if source not in node_ids:
            errors.append(f"edge {kind}: unknown source '{source}'")
        if target not in node_ids:
            errors.append(f"edge {kind}: unknown destination '{target}'")
        source_types, target_types = edge_types[kind]
        if source in node_ids and not node_types[source] <= source_types:
            errors.append(f"edge {kind}: invalid source type for '{source}'")
        if target in node_ids and not node_types[target] <= target_types:
            errors.append(f"edge {kind}: invalid destination type for '{target}'")
    return errors


def build_graph(documents: Any) -> dict[str, Any]:
    errors = validate_graph(documents)
    if errors:
        raise ValueError("; ".join(errors))

    nodes: dict[tuple[str, str], dict[str, str]] = {}
    for name in NODE_TYPES:
        for record in _items(documents, name):
            if not isinstance(record, dict) or not isinstance(record.get("id"), str):
                continue
            identifier = record["id"]
            kind = _node_type(name, record)
            nodes[(identifier, kind)] = {"id": identifier, "type": kind, "source_collection": name}

    edges = [
        {"from": source, "to": target, "kind": kind}
        for source, target, kind in sorted(_edges(documents))
    ]
    return {
        "schema_version": 1,
        "nodes": [nodes[key] for key in sorted(nodes)],
        "edges": edges,
        "stats": {"nodes": len(nodes), "edges": len(edges)},
    }
