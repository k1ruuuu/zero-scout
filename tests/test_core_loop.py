import pytest
import yaml

from helpers import registered_ids
from zero_scout.manifest import load_manifest
from zero_scout.phase_metadata import audit_metadata
from zero_scout.validate import load_yaml_file, read_text


def graph_data():
    return load_yaml_file("workflows/phase-graph.yaml")


def workflow_data():
    return load_yaml_file("workflows/core-loop.yaml")


def workflow_index():
    data = load_manifest()
    return {row["id"]: load_yaml_file(row["path"]) for row in data["workflows"] if row["id"] != "zs.graph.phases"}


def test_core_loop_is_an_entrypoint_not_the_transition_source():
    loop = workflow_data()
    assert loop["phase"] == "P01"
    assert loop["role"] == "entrypoint"
    assert loop["source_of_truth"] == "zs.graph.phases"
    assert "transitions" not in loop


def test_phase_graph_owns_all_hunting_transitions():
    graph = graph_data()
    pairs = {(row["from"], row["to"]) for row in graph["transitions"]}
    assert ("P06", "P07") in pairs
    assert ("P07", "P08") in pairs
    assert ("P08", "P09") in pairs
    assert ("P09", "P10") in pairs
    assert ("P06", "P09") in pairs
    assert all("P11" not in pair for pair in pairs)
    assert graph["entry_workflow"] == "zs.workflow.core-loop"
    assert next(row for row in graph["phases"] if row["id"] == "P11")["layer"] == "integration"


def test_core_loop_steps_cover_every_hunting_phase():
    loop = workflow_data()
    assert [step["id"] for step in loop["steps"]] == [f"S{number:02d}" for number in range(1, 11)]
    phases = set()
    for step in loop["steps"]:
        phases.add(step["phase"])
        if "optional_phase" in step:
            phases.add(step["optional_phase"])
    assert phases == {f"P{number:02d}" for number in range(1, 11)}
    report = loop["steps"][-1]
    assert report["phase"] == "P10" and report["schema"] == "zs.schema.finding"


def test_metadata_audit_accepts_the_current_graph():
    manifest = load_manifest()
    assert audit_metadata(manifest, graph_data(), workflow_index()) == []


def test_metadata_audit_rejects_bad_transitions():
    manifest = load_manifest()
    graph = graph_data()
    workflows = workflow_index()
    graph["transitions"][0]["to"] = "P11"
    failures = audit_metadata(manifest, graph, workflows)
    assert any("invalid to phase" in error for error in failures)

    graph = graph_data()
    graph["transitions"][0]["via"] = "zs.workflow.missing"
    assert any("not a registered workflow" in error for error in audit_metadata(manifest, graph, workflows))

    graph = graph_data()
    workflows["zs.workflow.core-loop"]["source_of_truth"] = "local.yaml"
    assert any("source_of_truth" in error for error in audit_metadata(manifest, graph, workflows))


def test_workflow_ids_are_registered():
    ids = registered_ids(load_manifest())
    assert {"zs.workflow.core-loop", "zs.graph.phases", "zs.workflow.correlation"} <= ids
