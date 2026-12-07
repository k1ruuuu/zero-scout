import pytest
import yaml

from helpers import copy_data, registered_ids, run_cli
from zero_scout.candidates import summarize, validate_candidates
from zero_scout.manifest import ROOT, load_manifest
from zero_scout.validate import read_text, validate

VALID_CANDIDATES = {
    "generated_at": "2026-12-05T00:00:00Z",
    "surface_ref": "surfaces.yaml",
    "authorization_ref": "program-page:example",
    "candidates": [
        {
            "id": "C001",
            "surface_id": "S001",
            "class": "IDOR / BOLA",
            "domain": "web",
            "hypothesis": "An owned user may read another owned user's object.",
            "boundary": "authorization",
            "status": "observed",
            "confidence": "strong",
            "observed_evidence": "Two test accounts returned different objects.",
            "next_action": "Promote to P06 validation.",
        }
    ],
}


@pytest.fixture
def candidate_file(tmp_path):
    path = tmp_path / "candidates.yaml"
    path.write_text(yaml.safe_dump(VALID_CANDIDATES), encoding="utf-8")
    return path


def copy_valid():
    return copy_data(VALID_CANDIDATES)


def test_valid_candidate_inventory_passes():
    assert validate_candidates(VALID_CANDIDATES) == []


def test_summary_counts_statuses():
    result = summarize(VALID_CANDIDATES)
    assert "candidates=1" in result
    assert "observed=1" in result


def test_invalid_status_and_confidence_are_rejected():
    data = copy_valid()
    data["candidates"][0]["status"] = "confirmed"
    data["candidates"][0]["confidence"] = "certain"
    errors = validate_candidates(data)
    assert any("status" in error for error in errors)
    assert any("confidence" in error for error in errors)


def test_duplicate_ids_and_forbidden_fields_are_rejected():
    data = copy_valid()
    data["candidates"].append(dict(data["candidates"][0]))
    data["candidates"][0]["token"] = "secret"
    errors = validate_candidates(data)
    assert any("duplicate" in error for error in errors)
    assert any("forbidden" in error for error in errors)


def test_killed_candidate_requires_a_reason():
    data = copy_valid()
    data["candidates"][0]["status"] = "killed"
    assert any("reason" in error for error in validate_candidates(data))
    data["candidates"][0]["notes"] = "behavior was intended"
    assert validate_candidates(data) == []


def test_promoted_candidate_requires_validation_ref():
    data = copy_valid()
    data["candidates"][0]["status"] = "promoted"
    assert any("validation_ref" in error for error in validate_candidates(data))
    data["candidates"][0]["validation_ref"] = "P06:VAL001"
    assert validate_candidates(data) == []


def test_missing_top_level_fields_are_rejected():
    errors = validate_candidates({"candidates": []})
    assert any("surface_ref" in error for error in errors)
    assert any("authorization_ref" in error for error in errors)


def test_candidate_schema_is_registered_with_matching_template():
    data = load_manifest()
    entry = next(item for item in data["contracts"] if item["id"] == "zs.schema.candidate")
    assert (ROOT / entry["template"]).is_file()
    template = read_text(entry["template"])
    for field in entry["template_fields"]:
        assert "{" + field + "}" in template
    assert validate() == []


def test_phase_four_is_available_with_entry_points():
    data = load_manifest()
    phase = next(item for item in data["phases"] if item["id"] == "P04")
    assert phase["status"] == "available"
    assert phase["skill"] in registered_ids(data)
    assert phase["workflow"] in registered_ids(data)
    graph = yaml.safe_load(read_text("workflows/phase-graph.yaml"))
    p04 = next(item for item in graph["phases"] if item["id"] == "P04")
    assert p04["built"] is True
    assert (ROOT / p04["entry"]).is_file()
    assert (ROOT / p04["workflow"]).is_file()


def test_vuln_research_workflow_references_resolve():
    data = load_manifest()
    ids = registered_ids(data)
    workflow = yaml.safe_load(read_text("workflows/vuln-research.yaml"))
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
        "V01", "V02", "V03", "V04", "V05", "V06", "V07"
    ]


@pytest.mark.parametrize(
    ("identifier", "domain"),
    [
        ("zs.ref.vuln.web", "web"),
        ("zs.ref.vuln.network", "network"),
        ("zs.ref.vuln.mobile", "mobile"),
        ("zs.ref.vuln.iot", "iot"),
    ],
)
def test_domain_playbooks_are_registered(identifier, domain):
    data = load_manifest()
    entry = next(item for item in data["references"] if item["id"] == identifier)
    text = read_text(entry["path"])
    assert "canonical_source: true" in text
    assert f"domain: {domain}" in text
    assert identifier in registered_ids(data)
    assert "hypothesis" in text.lower() or "not a finding" in text.lower()


def test_hypothesis_rule_is_registered():
    data = load_manifest()
    assert "zs.rules.hypothesis-discipline" in registered_ids(data)
    text = read_text("skills/zero-scout/rules/HYPOTHESIS-DISCIPLINE.md")
    assert "Kill criteria" in text
    assert "validation_ref" in text


def test_probe_tool_slot_is_contract_only():
    tools = yaml.safe_load(read_text("integrations/tools.yaml"))
    tool = next(item for item in tools["tools"] if item["id"] == "zs.tool.vulnprobe")
    assert tool["status"] == "contract-only"
    assert (ROOT / tool["contract"]).is_file()
    assert tool["output_schema"] in registered_ids(load_manifest())


def test_cli_accepts_valid_candidates(candidate_file):
    result = run_cli("candidates", str(candidate_file))
    assert result.returncode == 0, result.stderr
    assert "observed=1" in result.stdout


def test_cli_rejects_invalid_candidates(tmp_path):
    path = tmp_path / "bad.yaml"
    path.write_text("candidates: []\n", encoding="utf-8")
    result = run_cli("candidates", str(path))
    assert result.returncode == 1
    assert "generated_at" in result.stderr
