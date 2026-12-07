from pathlib import Path

import yaml

from zero_scout.phase_graph import validate_phase_graph
from zero_scout.validate import ROOT, read_text


def load_graph():
    return yaml.safe_load(read_text("workflows/phase-graph.yaml"))


def test_canonical_phase_graph_is_valid():
    assert validate_phase_graph(load_graph(), ROOT) == []


def test_unknown_dependency_is_rejected():
    graph = load_graph()
    next(p for p in graph["phases"] if p["id"] == "P06")["depends_on"] = ["P99"]
    assert any("unresolved phase reference 'P99'" in error for error in validate_phase_graph(graph, ROOT))


def test_dependency_cycle_is_rejected():
    graph = load_graph()
    next(p for p in graph["phases"] if p["id"] == "P03")["depends_on"] = ["P06"]
    assert any("cycle" in error for error in validate_phase_graph(graph, ROOT))


def test_optional_source_audit_does_not_block_validation():
    graph = load_graph()
    p06 = next(p for p in graph["phases"] if p["id"] == "P06")
    assert p06["depends_on"] == ["P04"]
    assert "P05" in p06.get("optional_inputs", [])


def test_p11_is_an_integration_layer():
    p11 = next(p for p in load_graph()["phases"] if p["id"] == "P11")
    assert p11.get("integration_layer") is True
    assert "workflow" not in p11


def _write_fixture(root: Path, workflows: dict[str, dict], phases: list[dict], registered: set[str]):
    (root / ".agents").mkdir(parents=True)
    manifest = {
        "canonical": [{"id": item} for item in registered],
        "workflows": [],
        "references": [],
        "contracts": [],
        "adapters": [],
    }
    (root / ".agents/manifest.yaml").write_text(yaml.safe_dump(manifest), encoding="utf-8")
    for path, workflow in workflows.items():
        destination = root / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(yaml.safe_dump(workflow), encoding="utf-8")
    return {"phases": phases}


def _workflow(phase, rules, consumes, produces):
    return {
        "phase": phase,
        "rules": rules,
        "consumes": consumes,
        "produces": produces,
        "steps": [{"id": "S01", "name": "fixture", "input": "input", "output": "output", "gate": "gate"}],
    }


def test_missing_mandatory_authorization_rule_is_rejected(tmp_path):
    required = {
        "zs.rules.authorization",
        "zs.rules.validation",
        "zs.rules.active-safety",
        "zs.rules.evidence",
        "zs.rules.poc-discipline",
        "zs.schema.candidate",
        "zs.schema.validation",
    }
    workflow = _workflow(
        "P06",
        ["zs.rules.authorization", "zs.rules.validation", "zs.rules.evidence"],
        ["zs.schema.candidate"],
        ["zs.schema.validation"],
    )
    graph = _write_fixture(
        tmp_path,
        {"workflows/p06.yaml": workflow},
        [{"id": "P06", "workflow": "workflows/p06.yaml"}],
        required,
    )
    errors = validate_phase_graph(graph, tmp_path)
    assert any("missing mandatory security rule 'zs.rules.poc-discipline'" in error for error in errors)


def test_required_dependency_must_have_compatible_schema_handoff(tmp_path):
    required = {
        "zs.rules.authorization",
        "zs.rules.active-safety",
        "zs.rules.hypothesis-discipline",
        "zs.rules.scope-intelligence",
        "zs.rules.validation",
        "zs.rules.evidence",
        "zs.rules.poc-discipline",
        "zs.schema.surface",
        "zs.schema.candidate",
        "zs.schema.validation",
    }
    p04 = _workflow(
        "P04",
        ["zs.rules.authorization", "zs.rules.active-safety", "zs.rules.hypothesis-discipline", "zs.rules.scope-intelligence"],
        ["zs.schema.surface"],
        ["zs.schema.surface"],
    )
    p06 = _workflow(
        "P06",
        ["zs.rules.authorization", "zs.rules.active-safety", "zs.rules.validation", "zs.rules.evidence", "zs.rules.poc-discipline"],
        ["zs.schema.candidate"],
        ["zs.schema.validation"],
    )
    graph = _write_fixture(
        tmp_path,
        {"workflows/p04.yaml": p04, "workflows/p06.yaml": p06},
        [
            {"id": "P04", "workflow": "workflows/p04.yaml"},
            {"id": "P06", "depends_on": ["P04"], "workflow": "workflows/p06.yaml"},
        ],
        required,
    )
    errors = validate_phase_graph(graph, tmp_path)
    assert any("no schema handoff" in error for error in errors)
