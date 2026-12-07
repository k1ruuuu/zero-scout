from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .schema_tools import load_yaml, validate_collection
from .validate import load_yaml_file


def schema() -> dict:
    return load_yaml_file(".agents/contracts/attack-surface-graph-schema.yaml")


def load_attack_surface_graph(path: str | Path) -> Any:
    return load_yaml(path)


def summarize_graph(data: dict[str, Any]) -> str:
    return f"nodes={len(data.get('nodes') or [])} edges={len(data.get('edges') or [])}"


def validate_attack_surface_graph(
    data: Any,
    graph_schema: dict | None = None,
    *,
    evidence_ids: set[str] | None = None,
) -> list[str]:
    graph_schema = graph_schema or schema()
    if not isinstance(data, dict):
        return ["attack surface graph must be a mapping"]

    errors = validate_collection(
        data,
        graph_schema,
        item_key="nodes",
        required_key="node_required",
    )
    node_ids = {
        node.get("id"): node
        for node in data.get("nodes") or []
        if isinstance(node, dict) and isinstance(node.get("id"), str)
    }
    if evidence_ids is None:
        evidence_ids = {
            str(node.get("label"))
            for node in data.get("nodes") or []
            if isinstance(node, dict) and node.get("type") == "evidence"
        }
    edge_schema = {
        "top_level_required": [],
        "edge_required": graph_schema.get("edge_required") or [],
        "enums": {"relation": (graph_schema.get("enums") or {}).get("relation", [])},
    }
    errors.extend(
        validate_collection(
            {"edges": data.get("edges")},
            edge_schema,
            item_key="edges",
            required_key="edge_required",
        )
    )

    edge_ids: set[str] = set()
    for index, edge in enumerate(data.get("edges") or []):
        if not isinstance(edge, dict):
            continue
        label = f"edges[{index}]"
        edge_id = edge.get("id")
        if isinstance(edge_id, str):
            if edge_id in edge_ids:
                errors.append(f"{label}: duplicate edge id '{edge_id}'")
            edge_ids.add(edge_id)
        for endpoint in ("from", "to"):
            target_id = edge.get(endpoint)
            if not isinstance(target_id, str) or target_id not in node_ids:
                errors.append(f"{label}: unresolved {endpoint} node '{target_id}'")
        refs = edge.get("evidence_refs") or []
        if not isinstance(refs, list):
            errors.append(f"{label}: evidence_refs must be a list")
        else:
            for ref in refs:
                if not isinstance(ref, str):
                    errors.append(f"{label}: evidence_refs entries must be strings")
                elif ref not in evidence_ids:
                    errors.append(f"{label}: unresolved evidence reference '{ref}'")

    for index, node in enumerate(data.get("nodes") or []):
        if not isinstance(node, dict):
            continue
        label = f"nodes[{index}]"
        refs = node.get("evidence_refs") or []
        if not isinstance(refs, list):
            errors.append(f"{label}: evidence_refs must be a list")
        else:
            for ref in refs:
                if not isinstance(ref, str):
                    errors.append(f"{label}: evidence_refs entries must be strings")
                elif evidence_ids is not None and ref not in evidence_ids:
                    errors.append(f"{label}: unresolved evidence reference '{ref}'")

        node_type = node.get("type")
        if node_type == "surface":
            parent = node_ids.get(node.get("asset_id"))
            if not parent or parent.get("type") not in {"asset", "identity", "service", "repository"}:
                errors.append(f"{label}: surface requires an existing asset/service/repository asset_id")
        if node_type == "candidate":
            parent = node_ids.get(node.get("surface_id"))
            if not parent or parent.get("type") != "surface":
                errors.append(f"{label}: candidate requires an existing surface_id")

    return errors


def _node_id(kind: str, value: Any) -> str:
    return f"{kind}:{value}"


def build_attack_surface_graph(
    *,
    assets: dict[str, Any] | None = None,
    surfaces: dict[str, Any] | None = None,
    candidates: dict[str, Any] | None = None,
    source_leads: dict[str, Any] | None = None,
    findings: dict[str, Any] | None = None,
    evidence: dict[str, Any] | None = None,
    graph_id: str = "zero-scout-engagement",
    generated_at: str | None = None,
) -> dict[str, Any]:
    """Build a deterministic graph from validated Zero-Scout record collections."""
    assets = assets or {}
    surfaces = surfaces or {}
    candidates = candidates or {}
    source_leads = source_leads or {}
    findings = findings or {}
    evidence = evidence or {}
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    asset_ids: dict[str, str] = {}
    surface_ids: dict[str, str] = {}
    candidate_ids: dict[str, str] = {}
    source_lead_ids: dict[str, str] = {}
    edge_counter = 0

    def add_edge(source: str, target: str, relation: str) -> None:
        nonlocal edge_counter
        edge_counter += 1
        edges.append({"id": f"E{edge_counter:05d}", "from": source, "to": target, "relation": relation})

    for asset in assets.get("assets") or []:
        if not isinstance(asset, dict) or not asset.get("id"):
            continue
        node_id = _node_id("asset", asset["id"])
        asset_ids[asset["id"]] = node_id
        asset_type = "identity" if asset.get("type") == "identity" else ("service" if asset.get("type") == "service" else "asset")
        nodes.append({
            "id": node_id,
            "type": asset_type,
            "label": str(asset.get("value", asset["id"])),
            "scope_status": asset.get("scope_status", "uncertain"),
            "source_ref": asset.get("source"),
            "authorization_ref": asset.get("authorization_ref"),
        })

    for surface in surfaces.get("surfaces") or []:
        if not isinstance(surface, dict) or not surface.get("id"):
            continue
        node_id = _node_id("surface", surface["id"])
        surface_ids[surface["id"]] = node_id
        parent = asset_ids.get(surface.get("asset_id"))
        parent_node = next((node for node in nodes if node["id"] == parent), None)
        nodes.append({
            "id": node_id,
            "type": "surface",
            "label": str(surface.get("value", surface["id"])),
            "scope_status": parent_node.get("scope_status", "uncertain") if parent_node else "uncertain",
            "source_ref": surface.get("source"),
            "asset_id": parent,
            "authorization_ref": surface.get("authorization_ref"),
        })
        if parent:
            add_edge(node_id, parent, "belongs_to")

    for candidate in candidates.get("candidates") or []:
        if not isinstance(candidate, dict) or not candidate.get("id"):
            continue
        node_id = _node_id("candidate", candidate["id"])
        candidate_ids[candidate["id"]] = node_id
        parent = surface_ids.get(candidate.get("surface_id"))
        parent_node = next((node for node in nodes if node["id"] == parent), None)
        nodes.append({
            "id": node_id,
            "type": "candidate",
            "label": str(candidate.get("hypothesis", candidate["id"])),
            "scope_status": parent_node.get("scope_status", "uncertain") if parent_node else "uncertain",
            "surface_id": parent,
            "authorization_ref": candidate.get("authorization_ref"),
        })
        if parent:
            add_edge(node_id, parent, "candidate_for")

    for lead in source_leads.get("leads") or []:
        if not isinstance(lead, dict) or not lead.get("id"):
            continue
        node_id = _node_id("source-lead", lead["id"])
        source_lead_ids[lead["id"]] = node_id
        nodes.append({
            "id": node_id,
            "type": "source_lead",
            "label": f"{lead.get('path', 'source')}:{lead.get('line', '?')}",
            "scope_status": "uncertain",
            "source_ref": lead.get("repo_ref"),
            "evidence_refs": [lead["evidence_ref"]] if lead.get("evidence_ref") else [],
        })
        candidate_parent = candidate_ids.get(lead.get("candidate_ref"))
        if candidate_parent:
            add_edge(node_id, candidate_parent, "source_supports")

    for finding in findings.get("findings") or []:
        if not isinstance(finding, dict) or not finding.get("id"):
            continue
        node_id = _node_id("finding", finding["id"])
        nodes.append({
            "id": node_id,
            "type": "finding",
            "label": str(finding.get("title", finding["id"])),
            "scope_status": "in-scope" if finding.get("status") in {"confirmed", "submitted", "closed"} else "uncertain",
        })
        candidate_parent = candidate_ids.get(finding.get("candidate_ref"))
        if candidate_parent:
            add_edge(node_id, candidate_parent, "validated_as")

    for item in evidence.get("evidence") or []:
        if not isinstance(item, dict) or not item.get("id"):
            continue
        node_id = _node_id("evidence", item["id"])
        nodes.append({
            "id": node_id,
            "type": "evidence",
            "label": str(item["id"]),
            "scope_status": "uncertain",
            "source_ref": item.get("artifact_path") or item.get("source"),
        })
        for related in item.get("related_refs") or []:
            target = (
                candidate_ids.get(related)
                or asset_ids.get(related)
                or surface_ids.get(related)
                or source_lead_ids.get(related)
                or _node_id("finding", related)
            )
            if any(node["id"] == target for node in nodes):
                add_edge(node_id, target, "evidenced_by")

    return {
        "graph_id": graph_id,
        "generated_at": generated_at or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "nodes": nodes,
        "edges": edges,
    }
