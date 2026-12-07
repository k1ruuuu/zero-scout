from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def _as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


REQUIRED_RULES = {
    "P02": {"zs.rules.authorization", "zs.rules.scope-triage", "zs.rules.scope-intelligence", "zs.rules.evidence"},
    "P03": {"zs.rules.authorization", "zs.rules.active-safety", "zs.rules.scope-triage", "zs.rules.scope-intelligence"},
    "P04": {"zs.rules.authorization", "zs.rules.active-safety", "zs.rules.hypothesis-discipline", "zs.rules.scope-intelligence"},
    "P05": {"zs.rules.authorization", "zs.rules.source-evidence"},
    "P06": {"zs.rules.authorization", "zs.rules.validation", "zs.rules.evidence", "zs.rules.poc-discipline"},
    "P07": {"zs.rules.authorization", "zs.rules.post-exploitation-scope"},
    "P08": {"zs.rules.authorization", "zs.rules.cleanup-integrity", "zs.rules.evidence"},
    "P09": {"zs.rules.authorization", "zs.rules.submission-gate", "zs.rules.evidence"},
    "P10": {"zs.rules.report-quality", "zs.rules.evidence"},
}


def _registered_ids(root: Path) -> set[str]:
    manifest_path = root / ".agents/manifest.yaml"
    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
    identifiers: set[str] = set()
    for group in ("canonical", "workflows", "references", "contracts", "adapters"):
        for item in manifest.get(group) or []:
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                identifiers.add(item["id"])
    return identifiers


def _workflow_contract_refs(workflow: dict[str, Any]) -> list[str]:
    refs: list[str] = []
    for field in ("rules", "references", "consumes", "produces", "optional_consumes"):
        refs.extend(ref for ref in _as_list(workflow.get(field)) if isinstance(ref, str) and ref.startswith("zs."))
    for field in ("schema", "scope_schema"):
        value = workflow.get(field)
        if isinstance(value, str) and value.startswith("zs."):
            refs.append(value)
    for step in workflow.get("steps") or []:
        if not isinstance(step, dict):
            continue
        for field in ("rules", "references"):
            refs.extend(ref for ref in _as_list(step.get(field)) if isinstance(ref, str) and ref.startswith("zs."))
        value = step.get("schema")
        if isinstance(value, str) and value.startswith("zs."):
            refs.append(value)
    return refs


def validate_phase_graph(graph: dict[str, Any], root: Path) -> list[str]:
    """Validate DAG structure, workflow contracts, required security gates, and data handoffs."""
    errors: list[str] = []
    phases = graph.get("phases")
    if not isinstance(phases, list):
        return ["phase graph: 'phases' must be a list"]

    registered = _registered_ids(root)
    by_id: dict[str, dict[str, Any]] = {}
    workflows: dict[str, dict[str, Any]] = {}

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

        workflow_path = phase.get("workflow")
        if not workflow_path or not (root / workflow_path).is_file():
            continue
        try:
            workflow = yaml.safe_load((root / workflow_path).read_text(encoding="utf-8")) or {}
        except (OSError, yaml.YAMLError) as exc:
            errors.append(f"{phase_id}: cannot parse workflow '{workflow_path}': {exc}")
            continue
        workflows[phase_id] = workflow
        if workflow.get("phase") != phase_id:
            errors.append(f"{phase_id}: workflow '{workflow_path}' declares phase '{workflow.get('phase')}'")

        for ref in _workflow_contract_refs(workflow):
            if ref not in registered:
                errors.append(f"{phase_id}: workflow references unregistered contract '{ref}'")

        step_ids: set[str] = set()
        steps = workflow.get("steps")
        if not isinstance(steps, list) or not steps:
            errors.append(f"{phase_id}: workflow must declare a non-empty steps list")
            steps = []
        all_rules = set(_as_list(workflow.get("rules")))
        for step_index, step in enumerate(steps):
            if not isinstance(step, dict):
                errors.append(f"{phase_id}: steps[{step_index}] must be a mapping")
                continue
            step_id = step.get("id")
            if not isinstance(step_id, str) or not step_id:
                errors.append(f"{phase_id}: steps[{step_index}] missing id")
            elif step_id in step_ids:
                errors.append(f"{phase_id}: duplicate workflow step id '{step_id}'")
            else:
                step_ids.add(step_id)
            for field in ("name", "input", "output", "gate"):
                if field not in step or step[field] in (None, ""):
                    errors.append(f"{phase_id}:{step_id or step_index}: missing step field '{field}'")
            all_rules.update(_as_list(step.get("rules")))

        for required_rule in REQUIRED_RULES.get(phase_id, set()):
            if required_rule not in all_rules:
                errors.append(f"{phase_id}: missing mandatory security rule '{required_rule}'")

        for next_phase in _as_list(workflow.get("next")):
            if next_phase not in {item.get("id") for item in phases if isinstance(item, dict)}:
                errors.append(f"{phase_id}: workflow next references unknown phase '{next_phase}'")

    edges: dict[str, list[str]] = {phase_id: [] for phase_id in by_id}
    for phase_id, phase in by_id.items():
        dependencies = _as_list(phase.get("depends_on"))
        optional_inputs = _as_list(phase.get("optional_inputs"))
        for dependency in dependencies + optional_inputs:
            if dependency not in by_id:
                errors.append(f"{phase_id}: unresolved phase reference '{dependency}'")
        for dependency in dependencies:
            if dependency in edges:
                edges[dependency].append(phase_id)

        consumer = workflows.get(phase_id, {})
        consumer_inputs = set(_as_list(consumer.get("consumes")))
        consumer_optional_inputs = set(_as_list(consumer.get("optional_consumes")))
        for dependency in dependencies:
            producer = workflows.get(dependency, {})
            produced = set(_as_list(producer.get("produces")))
            if produced and consumer_inputs and not produced.intersection(consumer_inputs):
                errors.append(
                    f"{phase_id}: required dependency {dependency} has no schema handoff "
                    f"(produces={sorted(produced)}, consumes={sorted(consumer_inputs)})"
                )
        for dependency in optional_inputs:
            producer = workflows.get(dependency, {})
            produced = set(_as_list(producer.get("produces")))
            if produced and consumer_optional_inputs and not produced.intersection(consumer_optional_inputs):
                errors.append(
                    f"{phase_id}: optional input {dependency} has no optional schema handoff "
                    f"(produces={sorted(produced)}, optional_consumes={sorted(consumer_optional_inputs)})"
                )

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

    return errors
