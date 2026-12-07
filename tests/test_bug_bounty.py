import pytest
import yaml

from helpers import copy_data, registered_ids, run_cli
from zero_scout.manifest import ROOT, load_manifest
from zero_scout.submissions import summarize, validate_submissions
from zero_scout.validate import read_text, validate

VALID_SUBMISSIONS = {
    "generated_at": "2026-12-05T00:00:00Z",
    "authorization_ref": "program-page:example",
    "submissions": [
        {
            "id": "SB001",
            "finding_ref": "F001",
            "program": "example-bounty",
            "scope_ref": "scope:2026-12-05",
            "duplicate_check_ref": "dup-check:001",
            "status": "ready",
            "severity_claim": "high",
            "severity_argument_ref": "arg:F001",
            "evidence_ref": "bundle/F001",
            "next_action": "Hand to P10 for report generation",
        }
    ],
}


@pytest.fixture
def submission_file(tmp_path):
    path = tmp_path / "submissions.yaml"
    path.write_text(yaml.safe_dump(VALID_SUBMISSIONS), encoding="utf-8")
    return path


def copy_valid():
    return copy_data(VALID_SUBMISSIONS)


def test_valid_submission_inventory_passes():
    assert validate_submissions(VALID_SUBMISSIONS) == []


def test_summary_counts_statuses():
    result = summarize(VALID_SUBMISSIONS)
    assert "submissions=1" in result
    assert "ready=1" in result


def test_ready_and_submitted_require_severity_argument_and_submitted_ref():
    data = copy_valid()
    del data["submissions"][0]["severity_argument_ref"]
    assert any("severity_argument_ref" in error for error in validate_submissions(data))

    data["submissions"][0]["severity_argument_ref"] = "arg:F001"
    data["submissions"][0]["status"] = "submitted"
    assert any("submitted_ref" in error for error in validate_submissions(data))

    data["submissions"][0]["submitted_ref"] = "platform:12345"
    assert validate_submissions(data) == []


def test_rejected_requires_a_reason():
    data = copy_valid()
    data["submissions"][0]["status"] = "rejected"
    assert any("reason" in error for error in validate_submissions(data))
    data["submissions"][0]["notes"] = "out of scope under current program terms"
    assert validate_submissions(data) == []


def test_invalid_status_and_severity_are_rejected():
    data = copy_valid()
    data["submissions"][0]["status"] = "auto-sent"
    data["submissions"][0]["severity_claim"] = "extreme"
    errors = validate_submissions(data)
    assert any("status" in error for error in errors)
    assert any("severity_claim" in error for error in errors)


def test_duplicate_ids_and_forbidden_fields_are_rejected():
    data = copy_valid()
    data["submissions"].append(dict(data["submissions"][0]))
    data["submissions"][0]["api_key"] = "secret"
    errors = validate_submissions(data)
    assert any("duplicate" in error for error in errors)
    assert any("forbidden" in error for error in errors)


def test_missing_top_level_fields_are_rejected():
    errors = validate_submissions({"submissions": []})
    assert any("generated_at" in error for error in errors)
    assert any("authorization_ref" in error for error in errors)


def test_submission_schema_is_registered_with_matching_template():
    data = load_manifest()
    entry = next(item for item in data["contracts"] if item["id"] == "zs.schema.submission")
    assert (ROOT / entry["template"]).is_file()
    template = read_text(entry["template"])
    for field in entry["template_fields"]:
        assert "{" + field + "}" in template
    assert validate() == []


def test_phase_nine_is_available_with_entry_points():
    data = load_manifest()
    phase = next(item for item in data["phases"] if item["id"] == "P09")
    assert phase["status"] == "available"
    assert phase["skill"] in registered_ids(data)
    assert phase["workflow"] in registered_ids(data)
    graph = yaml.safe_load(read_text("workflows/phase-graph.yaml"))
    p09 = next(item for item in graph["phases"] if item["id"] == "P09")
    assert p09["built"] is True
    assert (ROOT / p09["entry"]).is_file()
    assert (ROOT / p09["workflow"]).is_file()


def test_bounty_workflow_references_resolve():
    data = load_manifest()
    ids = registered_ids(data)
    workflow = yaml.safe_load(read_text("workflows/bounty.yaml"))
    assert workflow["skill"] in ids
    assert workflow["schema"] in ids
    for identifier in workflow["rules"]:
        assert identifier in ids
    for step in workflow["steps"]:
        for identifier in step.get("rules", []) + step.get("references", []):
            assert identifier in ids
        if "schema" in step:
            assert step["schema"] in ids
    assert [step["id"] for step in workflow["steps"]] == [
        "B01", "B02", "B03", "B04", "B05"
    ]


def test_submission_gate_rule_and_no_auto_submit():
    data = load_manifest()
    assert "zs.rules.submission-gate" in registered_ids(data)
    rule_text = read_text("skills/zero-scout/rules/SUBMISSION-GATE.md")
    phase_text = read_text("skills/zero-scout/phases/P09-bug-bounty.md")
    assert "Boundary with P10" in rule_text
    assert "No auto-submit" in phase_text


@pytest.mark.parametrize(
    ("identifier", "marker"),
    [
        ("zs.ref.bounty.triage", "Always-rejected patterns"),
        ("zs.ref.bounty.duplicate", "Root-cause comparison"),
        ("zs.ref.bounty.checklist", "Scope and eligibility"),
    ],
)
def test_bounty_references_are_registered(identifier, marker):
    data = load_manifest()
    entry = next(item for item in data["references"] if item["id"] == identifier)
    text = read_text(entry["path"])
    assert "canonical_source: true" in text
    assert marker in text
    assert entry["id"] in registered_ids(data)


def test_submission_tool_slot_is_contract_only():
    tools = yaml.safe_load(read_text("integrations/tools.yaml"))
    tool = next(item for item in tools["tools"] if item["id"] == "zs.tool.submission")
    assert tool["status"] == "contract-only"
    assert (ROOT / tool["contract"]).is_file()
    assert tool["output_schema"] in registered_ids(load_manifest())


def test_cli_accepts_valid_submissions(submission_file):
    result = run_cli("submissions", str(submission_file))
    assert result.returncode == 0, result.stderr
    assert "ready=1" in result.stdout


def test_cli_rejects_invalid_submissions(tmp_path):
    path = tmp_path / "bad.yaml"
    path.write_text("submissions: []\n", encoding="utf-8")
    result = run_cli("submissions", str(path))
    assert result.returncode == 1
    assert "generated_at" in result.stderr
