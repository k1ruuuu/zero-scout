import pytest
import yaml

from helpers import copy_data, run_cli
from zero_scout.manifest import load_manifest
from zero_scout.validate import load_yaml_file, read_text
from zero_scout.validations import validate_validations

TIERS = ("read-only", "controlled-state", "high-impact", "prohibited")
VALID = {
    "generated_at": "2026-12-06T00:00:00Z",
    "authorization_ref": "program-page:example",
    "validations": [
        {
            "id": "V001",
            "candidate_ref": "C001",
            "poc_ref": "poc/V001.md",
            "status": "passed",
            "poc_tier": "read-only",
            "gate_scope": True,
            "gate_reproducibility": True,
            "gate_boundary": True,
            "gate_impact": True,
            "gate_attacker_position": True,
            "gate_assumptions": True,
            "gate_evidence": True,
            "impact_statement": "One owned user read another owned user's record.",
            "boundary": "authorization",
            "finding_ref": "F001",
            "next_action": "Hand to report generation",
        }
    ],
}


def record():
    return copy_data(VALID)


def test_read_only_default_and_explicit_are_valid():
    assert validate_validations(VALID) == []
    data = record()
    del data["validations"][0]["poc_tier"]
    assert validate_validations(data) == []


def test_controlled_state_requires_isolation_ref():
    data = record()
    data["validations"][0]["poc_tier"] = "controlled-state"
    assert any("isolation_ref" in error for error in validate_validations(data))
    data["validations"][0]["isolation_ref"] = "test-account:user-a"
    assert validate_validations(data) == []


def test_high_impact_requires_isolation_ref():
    data = record()
    data["validations"][0]["poc_tier"] = "high-impact"
    assert any("isolation_ref" in error for error in validate_validations(data))
    data["validations"][0]["isolation_ref"] = "lab:isolated-target"
    assert validate_validations(data) == []


def test_prohibited_and_unknown_tiers_are_rejected():
    data = record()
    data["validations"][0].update(poc_tier="prohibited", isolation_ref="lab:isolated")
    assert any("never valid" in error for error in validate_validations(data))
    data["validations"][0]["poc_tier"] = "unknown"
    assert any("poc_tier" in error for error in validate_validations(data))


def test_schema_and_rule_declare_four_tiers():
    schema = load_yaml_file(".agents/contracts/validation-schema.yaml")
    assert tuple(schema["enums"]["poc_tier"]) == TIERS
    rule = read_text("skills/zero-scout/rules/POC-DISCIPLINE.md")
    for tier in TIERS:
        assert tier in rule
    assert "Uploading files, executing commands, or causing availability impact" not in rule
    assert "Tier 4 — never permitted" in rule


def test_validation_workflow_gates_reference_tiers():
    workflow = yaml.safe_load(read_text("workflows/validation.yaml"))
    plan = next(step for step in workflow["steps"] if step["id"] == "X02")
    replay = next(step for step in workflow["steps"] if step["id"] == "X03")
    assert "isolation_ref" in plan["gate"]
    assert "tier" in plan["gate"]
    assert "tier" in replay["gate"]


def test_manifest_template_includes_tier_fields():
    data = load_manifest()
    entry = next(item for item in data["contracts"] if item["id"] == "zs.schema.validation")
    assert {"poc_tier", "isolation_ref"} <= set(entry["template_fields"])


def test_cli_accepts_tiered_validation(tmp_path):
    source = tmp_path / "validations.yaml"
    source.write_text(yaml.safe_dump(VALID), encoding="utf-8")
    result = run_cli("validations", str(source))
    assert result.returncode == 0, result.stderr
    assert "passed=1" in result.stdout
