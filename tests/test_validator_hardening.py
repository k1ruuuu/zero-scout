import pytest

from helpers import copy_data
from test_enumeration import VALID_SURFACE_MAP
from test_recon import VALID_INVENTORY
from test_reporting import VALID_FINDING
from test_source_audit import VALID_LEADS
from test_validation_phase import VALID_RECORDS
from test_vuln_research import VALID_CANDIDATES
from zero_scout.manifest import load_manifest
from zero_scout.phase_metadata import audit_metadata
from zero_scout.review import validate_documents
from zero_scout.schema_tools import inspect_structure, validate_collection
from zero_scout.validate import load_yaml_file, read_text
from zero_scout.validations import validate_validations

CORRELATIONS = {
    "generated_at": "2026-12-06T00:00:00Z",
    "authorization_ref": "program-page:example",
    "correlations": [
        {
            "id": "CO001",
            "candidate_ref": "C001",
            "lead_ref": "L001",
            "root_cause": "object ownership check omitted",
            "disposition": "merged",
            "status": "correlated",
            "next_action": "Hand to P06",
        }
    ],
}


def surface_schema():
    return load_yaml_file(".agents/contracts/surface-schema.yaml")


def test_nested_forbidden_keys_are_detected_recursively():
    payload = copy_data(VALID_SURFACE_MAP)
    payload["metadata"] = {"deep": {"nested": [{"Api-Key": "not-for-logs"}]}}
    errors = validate_collection(payload, surface_schema(), item_key="surfaces", required_key="surface_required")
    assert any("forbidden field 'Api-Key'" in error for error in errors)


def test_cyclic_and_overdeep_containers_are_rejected():
    node = {}
    node["self"] = node
    assert any("cyclic container" in error for error in inspect_structure(node))

    nested = current = {}
    for _ in range(65):
        current["next"] = {}
        current = current["next"]
    assert any("nesting exceeds 64" in error for error in inspect_structure(nested))


def test_scalar_types_are_checked_not_only_presence():
    payload = copy_data(VALID_SURFACE_MAP)
    payload["generated_at"] = "2026-12-06"
    payload["surfaces"][0]["auth_required"] = "yes"
    errors = validate_collection(payload, surface_schema(), item_key="surfaces", required_key="surface_required")
    assert any("timestamp with a timezone" in error for error in errors)
    assert any("boolean" in error for error in errors)


def documents():
    return {
        "assets": copy_data(VALID_INVENTORY),
        "surfaces": copy_data(VALID_SURFACE_MAP),
        "candidates": copy_data(VALID_CANDIDATES),
        "leads": copy_data(VALID_LEADS),
        "validations": copy_data(VALID_RECORDS),
        "correlations": copy_data(CORRELATIONS),
        "findings": copy_data(VALID_FINDING),
    }


def test_cross_schema_references_are_valid():
    assert set(validate_documents(documents())) >= {"candidates", "correlations", "leads"}


@pytest.mark.parametrize(
    "collection, field",
    [("correlations", "candidate_ref"), ("correlations", "lead_ref"), ("validations", "correlation_ref")],
)
def test_dangling_cross_schema_references_are_rejected(collection, field):
    payload = documents()
    if collection == "validations":
        payload[collection]["validations"][0][field] = "CO999"
    else:
        payload[collection]["correlations"][0][field] = "missing"
    with pytest.raises(ValueError, match="unknown ID"):
        validate_documents(payload)


def test_workflow_graph_rejects_missing_authorization_and_bad_transition():
    manifest = load_manifest()
    graph = load_yaml_file("workflows/phase-graph.yaml")
    workflows = {
        row["id"]: load_yaml_file(row["path"])
        for row in manifest["workflows"]
        if row["id"] != "zs.graph.phases"
    }
    assert audit_metadata(manifest, graph, workflows) == []

    broken = copy_data(workflows)
    broken["zs.workflow.vuln-research"]["rules"].remove("zs.rules.authorization")
    assert any("missing authorization rule" in error for error in audit_metadata(manifest, graph, broken))

    broken_graph = copy_data(graph)
    broken_graph["transitions"][0]["to"] = "P99"
    assert any("invalid to phase" in error for error in audit_metadata(manifest, broken_graph, workflows))


def test_golden_report_is_still_exact(tmp_path):
    from helpers import run_cli

    document = {
        "id": "F1", "title": "Synthetic configuration review", "target": "example.test",
        "phase": "P10", "class": "Configuration", "severity": "informational", "cvss": "N/A",
        "status": "candidate", "confidence": "speculative", "summary": "The fixture labels need review.",
        "impact": "No impact was observed.", "reproduction": "Compare the provided offline records.",
        "evidence": ["redacted-fixture.txt"], "remediation": "Document the expected labels.",
    }
    source = tmp_path / "finding.yaml"
    source.write_text(__import__("yaml").safe_dump(document), encoding="utf-8")
    result = run_cli("render", str(source))
    assert result.returncode == 0, result.stderr
    from zero_scout.manifest import ROOT

    assert result.stdout == (ROOT / "tests/fixtures/offline-report.md").read_text(encoding="utf-8")


def test_validation_schema_still_accepts_tiered_records():
    assert validate_validations({"validations": []})[0].startswith("missing top-level field")
