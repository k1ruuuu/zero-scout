from helpers import copy_data
from zero_scout.manifest import load_manifest
from zero_scout.phase_metadata import audit_metadata
from zero_scout.validate import load_yaml_file, read_text


def context():
    manifest = load_manifest()
    graph = load_yaml_file("workflows/phase-graph.yaml")
    workflows = {
        row["id"]: load_yaml_file(row["path"])
        for row in manifest["workflows"]
        if row["id"] != "zs.graph.phases"
    }
    return manifest, graph, workflows


def test_current_transitions_have_compatible_inputs_and_outputs():
    manifest, graph, workflows = context()
    assert audit_metadata(manifest, graph, workflows) == []


def test_incompatible_transition_is_detected():
    manifest, graph, workflows = context()
    broken = copy_data(workflows)
    broken["zs.workflow.validation"]["consumes"] = ["zs.schema.asset"]
    failures = audit_metadata(manifest, graph, broken)
    assert any("output does not match" in error for error in failures)


def test_bridge_output_incompatibility_is_detected():
    manifest, graph, workflows = context()
    broken = copy_data(workflows)
    broken["zs.workflow.correlation"]["produces"] = ["zs.schema.candidate"]
    failures = audit_metadata(manifest, graph, broken)
    assert any("bridge output does not match" in error for error in failures)


def test_unregistered_io_schema_is_rejected():
    manifest, graph, workflows = context()
    broken = copy_data(workflows)
    broken["zs.workflow.recon"]["produces"] = ["zs.schema.missing"]
    failures = audit_metadata(manifest, graph, broken)
    assert any("unknown reference" in error for error in failures)
