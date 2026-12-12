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
    broken["zs.workflow.validation"]["consumes_required"] = ["zs.schema.asset"]
    failures = audit_metadata(manifest, graph, broken)
    assert any("required input unavailable" in error for error in failures)


def test_bridge_output_incompatibility_is_detected():
    manifest, graph, workflows = context()
    broken = copy_data(workflows)
    broken["zs.workflow.correlation"]["produces"] = ["zs.schema.candidate"]
    failures = audit_metadata(manifest, graph, broken)
    assert any("required input unavailable" in error for error in failures)


def test_all_required_inputs_must_be_available():
    manifest, graph, workflows = context()
    broken = copy_data(workflows)
    broken["zs.workflow.enumeration"]["consumes_required"] = ["zs.schema.asset", "zs.schema.finding"]
    failures = audit_metadata(manifest, graph, broken)
    assert any("unavailable ['zs.schema.finding']" in error for error in failures)


def test_unregistered_io_schema_is_rejected():
    manifest, graph, workflows = context()
    broken = copy_data(workflows)
    broken["zs.workflow.recon"]["produces"] = ["zs.schema.missing"]
    failures = audit_metadata(manifest, graph, broken)
    assert any("unknown reference" in error for error in failures)


def test_transition_cycle_is_detected():
    manifest, graph, workflows = context()
    broken = copy_data(graph)
    broken["transitions"].append({"from": "P10", "to": "P01", "condition": "cycle probe"})
    failures = audit_metadata(manifest, broken, workflows)
    assert any("cyclic transitions" in error for error in failures)


def test_optional_dependencies_are_validated_but_not_required():
    manifest, graph, workflows = context()
    graph_phases = {row["id"]: row for row in graph["phases"]}
    assert graph_phases["P06"]["depends_on"] == ["P04"]
    assert graph_phases["P06"]["optional_depends_on"] == ["P05"]
    assert graph_phases["P08"]["depends_on"] == ["P06"]
    assert graph_phases["P08"]["optional_depends_on"] == ["P07"]
    assert graph_phases["P08"]["trigger"] == "authorized-state-change"
    pairs = {(row["from"], row["to"]) for row in graph["transitions"]}
    assert ("P06", "P08") in pairs

    broken = copy_data(graph)
    broken["phases"][5]["optional_depends_on"] = ["P99"]
    assert any("unknown reference" in error for error in audit_metadata(manifest, broken, workflows))


def test_cleanup_workflow_is_authorization_gated():
    _, _, workflows = context()
    assert "zs.rules.authorization" in workflows["zs.workflow.cleanup"]["rules"]


def test_workflow_next_must_be_declared_in_graph():
    manifest, graph, workflows = context()
    broken = copy_data(workflows)
    broken["zs.workflow.validation"]["next"] = ["P10"]
    assert any("next destination not declared" in error for error in audit_metadata(manifest, graph, broken))


def test_manifest_dependency_drift_rejected():
    manifest, graph, workflows = context()
    broken = copy_data(manifest)
    next(row for row in broken["phases"] if row["id"] == "P06")["depends_on"] = ["P05"]
    assert any("graph and manifest depends_on disagree" in error for error in audit_metadata(broken, graph, workflows))
