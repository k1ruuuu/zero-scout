import pytest
import yaml

from helpers import copy_data, registered_ids, run_cli
from zero_scout.leads import summarize, validate_leads
from zero_scout.manifest import ROOT, load_manifest
from zero_scout.schema_tools import validate_status_requirements
from zero_scout.validate import read_text, validate

VALID_LEADS = {
    "generated_at": "2026-12-05T00:00:00Z",
    "repo_ref": "example/app",
    "commit": "abc123",
    "authorization_ref": "program-page:example",
    "leads": [
        {
            "id": "L001",
            "path": "src/app.py",
            "line": 42,
            "language": "python",
            "pattern_class": "unsafe-deserialization",
            "entry_point": "POST /api/import",
            "call_path": "route -> service -> loader",
            "reachability": "confirmed",
            "status": "verified",
            "evidence_ref": "review/lead-L001.md",
            "next_action": "Hand to P04 for runtime hypothesis",
        }
    ],
}


@pytest.fixture
def lead_file(tmp_path):
    path = tmp_path / "leads.yaml"
    path.write_text(yaml.safe_dump(VALID_LEADS), encoding="utf-8")
    return path


def copy_valid():
    return copy_data(VALID_LEADS)


def test_valid_lead_inventory_passes():
    assert validate_leads(VALID_LEADS) == []


def test_summary_counts_reachability():
    result = summarize(VALID_LEADS)
    assert "leads=1" in result
    assert "confirmed=1" in result


def test_invalid_language_and_reachability_are_rejected():
    data = copy_valid()
    data["leads"][0]["language"] = "rust"
    data["leads"][0]["reachability"] = "maybe"
    errors = validate_leads(data)
    assert any("language" in error for error in errors)
    assert any("reachability" in error for error in errors)


def test_duplicate_ids_and_forbidden_fields_are_rejected():
    data = copy_valid()
    data["leads"].append(dict(data["leads"][0]))
    data["leads"][0]["password"] = "secret"
    errors = validate_leads(data)
    assert any("duplicate" in error for error in errors)
    assert any("forbidden" in error for error in errors)


def test_killed_lead_requires_a_reason():
    data = copy_valid()
    data["leads"][0]["status"] = "killed"
    assert any("reason" in error for error in validate_leads(data))
    data["leads"][0]["notes"] = "dead code in pinned commit"
    assert validate_leads(data) == []


def test_promoted_lead_requires_validation_ref():
    data = copy_valid()
    data["leads"][0]["status"] = "promoted"
    assert any("validation_ref" in error for error in validate_leads(data))
    data["leads"][0]["validation_ref"] = "P06:VAL001"
    assert validate_leads(data) == []


def test_missing_commit_and_repo_are_rejected():
    errors = validate_leads({"leads": []})
    assert any("repo_ref" in error for error in errors)
    assert any("commit" in error for error in errors)


def test_status_helper_is_shared_between_phases():
    data = copy_valid()
    data["leads"][0]["status"] = "killed"
    errors = validate_status_requirements(data, item_key="leads", noun="lead")
    assert any("killed lead" in error for error in errors)


def test_source_lead_schema_is_registered_with_matching_template():
    data = load_manifest()
    entry = next(item for item in data["contracts"] if item["id"] == "zs.schema.source-lead")
    assert (ROOT / entry["template"]).is_file()
    template = read_text(entry["template"])
    for field in entry["template_fields"]:
        assert "{" + field + "}" in template
    assert validate() == []


def test_phase_five_is_available_with_entry_points():
    data = load_manifest()
    phase = next(item for item in data["phases"] if item["id"] == "P05")
    assert phase["status"] == "available"
    assert phase["skill"] in registered_ids(data)
    assert phase["workflow"] in registered_ids(data)
    graph = yaml.safe_load(read_text("workflows/phase-graph.yaml"))
    p05 = next(item for item in graph["phases"] if item["id"] == "P05")
    assert p05["built"] is True
    assert (ROOT / p05["entry"]).is_file()
    assert (ROOT / p05["workflow"]).is_file()


def test_source_audit_workflow_references_resolve():
    data = load_manifest()
    ids = registered_ids(data)
    workflow = yaml.safe_load(read_text("workflows/source-audit.yaml"))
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
        "A01", "A02", "A03", "A04", "A05", "A06"
    ]


@pytest.mark.parametrize(
    ("identifier", "marker"),
    [
        ("zs.ref.audit.reachability", "Call-path checks"),
        ("zs.ref.audit.patterns", "## Python"),
    ],
)
def test_audit_references_are_registered(identifier, marker):
    data = load_manifest()
    entry = next(item for item in data["references"] if item["id"] == identifier)
    text = read_text(entry["path"])
    assert "canonical_source: true" in text
    assert marker in text
    assert identifier in registered_ids(data)


def test_source_evidence_rule_is_registered():
    data = load_manifest()
    assert "zs.rules.source-evidence" in registered_ids(data)
    text = read_text("skills/zero-scout/rules/SOURCE-EVIDENCE.md")
    assert "Redaction" in text
    assert "commit" in text
    assert "runtime" in text


def test_source_leads_are_not_runtime_findings():
    text = read_text("skills/zero-scout/phases/P05-source-audit.md")
    assert "not a finding" in text
    assert "runtime" in text.lower()


def test_audit_tool_slot_is_contract_only():
    tools = yaml.safe_load(read_text("integrations/tools.yaml"))
    tool = next(item for item in tools["tools"] if item["id"] == "zs.tool.audit")
    assert tool["status"] == "contract-only"
    assert (ROOT / tool["contract"]).is_file()
    assert tool["output_schema"] in registered_ids(load_manifest())


def test_cli_accepts_valid_leads(lead_file):
    result = run_cli("leads", str(lead_file))
    assert result.returncode == 0, result.stderr
    assert "confirmed=1" in result.stdout


def test_cli_rejects_invalid_leads(tmp_path):
    path = tmp_path / "bad.yaml"
    path.write_text("leads: []\n", encoding="utf-8")
    result = run_cli("leads", str(path))
    assert result.returncode == 1
    assert "generated_at" in result.stderr
