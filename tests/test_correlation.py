import os
import subprocess
import sys

import pytest
import yaml

from helpers import copy_data, registered_ids, run_cli
from zero_scout.correlations import summarize, validate_correlations
from zero_scout.manifest import ROOT, load_manifest
from zero_scout.validate import read_text, validate

VALID = {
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
            "merged_candidate_ref": "C002",
            "next_action": "Hand merged candidate to P06",
        }
    ],
}


@pytest.fixture
def correlation_file(tmp_path):
    path = tmp_path / "correlations.yaml"
    path.write_text(yaml.safe_dump(VALID), encoding="utf-8")
    return path


def test_valid_correlation_passes():
    assert validate_correlations(VALID) == []


def test_summary_counts_dispositions():
    assert "merged=1" in summarize(VALID)


def test_invalid_status_and_disposition_are_rejected():
    data = copy_data(VALID)
    data["correlations"][0]["status"] = "promoted"
    data["correlations"][0]["disposition"] = "unknown"
    errors = validate_correlations(data)
    assert any("status" in error for error in errors)
    assert any("disposition" in error for error in errors)


def test_killed_requires_reason_and_forbidden_fields_are_rejected():
    data = copy_data(VALID)
    data["correlations"][0]["status"] = "killed"
    assert any("reason" in error for error in validate_correlations(data))
    data["correlations"][0]["notes"] = "source lead belongs to another component"
    data["correlations"][0]["cookie"] = "session=secret"
    assert any("forbidden" in error for error in validate_correlations(data))


def test_schema_is_registered_with_matching_template():
    data = load_manifest()
    entry = next(item for item in data["contracts"] if item["id"] == "zs.schema.correlation")
    assert (ROOT / entry["template"]).is_file()
    template = read_text(entry["template"])
    for field in entry["template_fields"]:
        assert "{" + field + "}" in template
    assert validate() == []


def test_phases_four_and_five_are_parallel_before_correlation():
    graph = yaml.safe_load(read_text("workflows/phase-graph.yaml"))
    by_id = {phase["id"]: phase for phase in graph["phases"]}
    assert by_id["P04"]["depends_on"] == ["P03"]
    assert by_id["P05"]["depends_on"] == ["P03"]
    assert by_id["P06"]["depends_on"] == ["P04"]
    assert by_id["P06"]["optional_depends_on"] == ["P05"]
    for phase_id in ("P04", "P05", "P06"):
        assert by_id[phase_id]["correlation"] == "zs.workflow.correlation"


def test_no_workflow_feeds_back_into_phase_four():
    research = yaml.safe_load(read_text("workflows/vuln-research.yaml"))
    audit = yaml.safe_load(read_text("workflows/source-audit.yaml"))
    assert "optional_input" not in research
    assert research["correlation"] == "zs.workflow.correlation"
    assert audit["handoff"] == ["zs.workflow.correlation"]
    assert audit["steps"][-1]["id"] == "A06" and audit["steps"][-1]["next"] == "P06"


def test_correlation_workflow_references_resolve():
    data = load_manifest()
    ids = registered_ids(data)
    workflow = yaml.safe_load(read_text("workflows/correlation.yaml"))
    assert workflow["schema"] in ids
    for identifier in workflow["rules"]:
        assert identifier in ids
    for step in workflow["steps"]:
        for identifier in step.get("rules", []) + step.get("references", []):
            assert identifier in ids
        if "schema" in step:
            assert step["schema"] in ids
    assert [step["id"] for step in workflow["steps"]] == ["C01", "C02", "C03", "C04"]


def test_rule_and_reference_are_registered():
    ids = registered_ids(load_manifest())
    assert "zs.rules.candidate-correlation" in ids
    assert "zs.ref.correlation.method" in ids
    rule_text = read_text("skills/zero-scout/rules/CANDIDATE-CORRELATION.md")
    assert "Never mark a record promoted here" in rule_text


def test_cli_accepts_valid_correlation(correlation_file):
    result = run_cli("correlations", str(correlation_file))
    assert result.returncode == 0, result.stderr
    assert "merged=1" in result.stdout
