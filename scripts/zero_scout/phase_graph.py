from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def validate_phase_graph(graph: dict[str, Any], root: Path) -> list[str]:
    """Validate phase identifiers, dependencies, workflow pointers, and DAG integrity."""
    errors: list[str] = []
    phases = graph.get("phases")
    if not isinstance(phases, list):
        return ["phase graph: 'phases' must be a list"]

    by_id: dict[str, dict[str, Any]] = {}
    for index, phase in enumerate(phases):
        if not isinstance(phase, dict):
            errors.append(f"phases[{index}] must be a mapping")
            continue
        phase_id = phase.get("id")
        if not isinstance(phase_id, str) or not phase_id:
            errors.append(f"phases[{index}] missing id")
            continue
        if phase_id in by_id:
            errors.append(f"duplicate phase id '{phase_id}'")
        by_id[phase_id] = phase
        for field in ("entry", "workflow"):
            path = phase.get(field)
            if path and not (root / path).is_file():
                errors.append(f"{phase_id}: missing {field} file '{path}'")

    edges: dict[str, list[str]] = {phase_id: [] for phase_id in by_id}
    for phase_id, phase in by_id.items():
        dependencies = phase.get("depends_on") or []
        optional_inputs = phase.get("optional_inputs") or []
        if not isinstance(dependencies, list):
            errors.append(f"{phase_id}: depends_on must be a list")
            dependencies = []
        if not isinstance(optional_inputs, list):
            errors.append(f"{phase_id}: optional_inputs must be a list")
            optional_inputs = []
        for dependency in dependencies + optional_inputs:
            if dependency not in by_id:
                errors.append(f"{phase_id}: unresolved phase reference '{dependency}'")
        for dependency in dependencies:
            if dependency in edges:
                edges[dependency].append(phase_id)

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> None:
        if node in visiting:
            errors.append(f"phase dependency cycle includes '{node}'")
            return
        if node in visited:
            return
        visiting.add(node)
        for child in edges.get(node, []):
            visit(child)
        visiting.remove(node)
        visited.add(node)

    for phase_id in edges:
        visit(phase_id)

    for phase_id, phase in by_id.items():
        workflow_path = phase.get("workflow")
        if not workflow_path or not (root / workflow_path).is_file():
            continue
        try:
            workflow = yaml.safe_load((root / workflow_path).read_text(encoding="utf-8")) or {}
        except (OSError, yaml.YAMLError) as exc:
            errors.append(f"{phase_id}: cannot parse workflow '{workflow_path}': {exc}")
            continue
        if workflow.get("phase") != phase_id:
            errors.append(f"{phase_id}: workflow '{workflow_path}' declares phase '{workflow.get('phase')}'")
        for next_phase in workflow.get("next") or []:
            if next_phase not in by_id:
                errors.append(f"{phase_id}: workflow next references unknown phase '{next_phase}'")
    return errors
