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
