import pytest
import yaml

from helpers import copy_data, registered_ids, run_cli
from zero_scout.manifest import ROOT, load_manifest
from zero_scout.validate import read_text, validate
from zero_scout.validations import summarize, validate_validations

VALID_RECORDS = {
    "generated_at": "2026-12-05T00:00:00Z",
    "authorization_ref": "program-page:example",
    "validations": [
        {
            "id": "V001",
            "candidate_ref": "C001",
            "poc_ref": "poc/V001.md",
            "status": "passed",
            "gate_scope": True,
            "gate_reproducibility": True,
            "gate_boundary": True,
            "gate_impact": True,
            "gate_attacker_position": True,
            "gate_assumptions": True,
            "gate_evidence": True,
            "reproduction_count": 2,
            "impact_statement": "One owned user read another owned user's record.",
            "boundary": "authorization",
            "finding_ref": "F001",
            "next_action": "Hand to report generation",
        }
    ],
}


@pytest.fixture
def validation_file(tmp_path):
    path = tmp_path / "validations.yaml"
    path.write_text(yaml.safe_dump(VALID_RECORDS), encoding="utf-8")
    return path


def copy_valid():
    return copy_data(VALID_RECORDS)


def test_valid_record_passes():
    assert validate_validations(VALID_RECORDS) == []


def test_summary_counts_statuses():
    result = summarize(VALID_RECORDS)
    assert "validations=1" in result
    assert "passed=1" in result


def test_passed_requires_every_gate():
    data = copy_valid()
    data["validations"][0]["gate_impact"] = False
    errors = validate_validations(data)
    assert any("gate_impact" in error for error in errors)


def test_gates_must_be_booleans():
    data = copy_valid()
    data["validations"][0]["gate_scope"] = "yes"
    assert any("boolean" in error for error in validate_validations(data))


def test_passed_requires_finding_ref():
    data = copy_valid()
    del data["validations"][0]["finding_ref"]
    assert any("finding_ref" in error for error in validate_validations(data))


def test_failed_requires_a_reason():
    data = copy_valid()
    data["validations"][0]["status"] = "failed"
    assert any("reason" in error for error in validate_validations(data))
    data["validations"][0]["notes"] = "second run did not reproduce"
    assert validate_validations(data) == []


def test_pending_is_allowed():
    data = copy_valid()
    data["validations"][0]["status"] = "pending"
    assert validate_validations(data) == []


def test_duplicate_ids_and_forbidden_fields_are_rejected():
    data = copy_valid()
    data["validations"].append(dict(data["validations"][0]))
    data["validations"][0]["cookie"] = "session=secret"
    errors = validate_validations(data)
    assert any("duplicate" in error for error in errors)
    assert any("forbidden" in error for error in errors)


def test_missing_top_level_fields_are_rejected():
    errors = validate_validations({"validations": []})
    assert any("generated_at" in error for error in errors)
    assert any("authorization_ref" in error for error in errors)


def test_validation_schema_is_registered_with_matching_template():
    data = load_manifest()
    entry = next(item for item in data["contracts"] if item["id"] == "zs.schema.validation")
    assert (ROOT / entry["template"]).is_file()
    template = read_text(entry["template"])
    for field in entry["template_fields"]:
        assert "{" + field + "}" in template
    assert validate() == []


def test_phase_six_is_available_with_entry_points():
    data = load_manifest()
    phase = next(item for item in data["phases"] if item["id"] == "P06")
    assert phase["status"] == "available"
    assert phase["skill"] in registered_ids(data)
    assert phase["workflow"] in registered_ids(data)
    graph = yaml.safe_load(read_text("workflows/phase-graph.yaml"))
    p06 = next(item for item in graph["phases"] if item["id"] == "P06")
    assert p06["built"] is True
    assert (ROOT / p06["entry"]).is_file()
    assert (ROOT / p06["workflow"]).is_file()


def test_validation_workflow_references_resolve():
    data = load_manifest()
    ids = registered_ids(data)
    workflow = yaml.safe_load(read_text("workflows/validation.yaml"))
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
        "X01", "X02", "X03", "X04", "X05", "X06"
    ]


def test_validation_rule_is_reused_not_rewritten():
    data = load_manifest()
    assert "zs.rules.validation" in registered_ids(data)
    text = read_text("skills/zero-scout/phases/P06-exploit-validation.md")
    rule_text = read_text("skills/zero-scout/rules/VALIDATION.md")
    assert "zs.rules.validation" in text
    canonical_question = "Is the asset and the tested behavior inside written authorization?"
    assert canonical_question not in text
    assert canonical_question in rule_text
    assert "## 5. Severity policy" not in text


def test_poc_rule_is_registered():
    data = load_manifest()
    assert "zs.rules.poc-discipline" in registered_ids(data)
    text = read_text("skills/zero-scout/rules/POC-DISCIPLINE.md")
    assert "Reproduce twice" in text or "two successful reproductions" in text
    assert "Tier 4 — never permitted" in text


@pytest.mark.parametrize(
    ("identifier", "marker"),
    [
        ("zs.ref.validation.poc", "One-variable discipline"),
        ("zs.ref.validation.impact", "## Prove the boundary"),
    ],
)
def test_validation_references_are_registered(identifier, marker):
    data = load_manifest()
    entry = next(item for item in data["references"] if item["id"] == identifier)
    text = read_text(entry["path"])
    assert "canonical_source: true" in text
    assert marker in text
    assert identifier in registered_ids(data)


def test_poc_tool_slot_is_contract_only():
    tools = yaml.safe_load(read_text("integrations/tools.yaml"))
    tool = next(item for item in tools["tools"] if item["id"] == "zs.tool.poc")
    assert tool["status"] == "contract-only"
    assert (ROOT / tool["contract"]).is_file()
    assert tool["output_schema"] in registered_ids(load_manifest())


def test_cli_accepts_valid_records(validation_file):
    result = run_cli("validations", str(validation_file))
    assert result.returncode == 0, result.stderr
    assert "passed=1" in result.stdout


def test_cli_rejects_invalid_records(tmp_path):
    path = tmp_path / "bad.yaml"
    path.write_text("validations: []\n", encoding="utf-8")
    result = run_cli("validations", str(path))
    assert result.returncode == 1
    assert "generated_at" in result.stderr
