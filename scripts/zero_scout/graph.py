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


def _index(documents: dict, name: str) -> dict[str, dict]:
    payload = documents.get(name)
    if payload is None:
        return {}
    if "findings" in payload and name == "findings":
        payload = {"findings": [payload]}
    return {record["id"]: record for record in records(payload, name) if isinstance(record, dict) and isinstance(record.get("id"), str)}


def build_graph(documents: dict) -> dict[str, Any]:
    if not isinstance(documents, dict):
        raise ValueError("graph bundle must be a mapping")
    unknown = set(documents) - set(VALIDATORS)
    if unknown:
        raise ValueError(f"graph bundle contains unknown document types: {sorted(unknown)}")

    nodes: dict[tuple[str, str], dict[str, str]] = {}
    edges: set[tuple[str, str, str]] = set()

    for name, node_type in NODE_TYPES.items():
        for identifier, record in _index(documents, name).items():
            kind = "identity" if node_type == "surface" and record.get("type") == "role" else node_type
            nodes[(identifier, kind)] = {"id": identifier, "type": kind, "source_collection": name}
            if name == "surfaces" and record.get("asset_id"):
                edges.add((record["asset_id"], identifier, "exposes"))
            if name == "candidates" and record.get("surface_id"):
                edges.add((record["surface_id"], identifier, "hypothesis_for"))
            if name == "correlations":
                for field in ("candidate_ref", "lead_ref"):
                    if record.get(field):
                        edges.add((record[field], identifier, "correlated_with"))
            if name == "validations":
                if record.get("candidate_ref"):
                    edges.add((record["candidate_ref"], identifier, "tested_by"))
                if record.get("finding_ref"):
                    edges.add((identifier, record["finding_ref"], "produced"))

    return {
        "schema_version": 1,
        "nodes": [nodes[key] for key in sorted(nodes)],
        "edges": [{"from": source, "to": target, "kind": kind} for source, target, kind in sorted(edges)],
        "stats": {"nodes": len(nodes), "edges": len(edges)},
    }
