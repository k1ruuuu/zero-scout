import pytest

from zero_scout.manifest import load_manifest
from zero_scout.validate import load_yaml_file, read_text


def test_adaptive_rule_and_reference_are_registered():
    data = load_manifest()
    ids = {row["id"] for row in data["canonical"] + data["references"]}
    assert {"zs.rules.adaptive-strategy", "zs.ref.research.adaptive"} <= ids
    rule = read_text("skills/zero-scout/rules/ADAPTIVE-STRATEGY.md")
    reference = read_text("references/research/ADAPTIVE-STRATEGY.md")
    assert "Attempt budget" in rule
    assert "Anti-patterns" in reference
    assert "Replaying the same payload" in reference


def test_workflow_uses_adaptive_strategy_on_failures():
    workflow = load_yaml_file("workflows/vuln-research.yaml")
    assert "zs.rules.adaptive-strategy" in workflow["rules"]
    steps = {step["id"]: step for step in workflow["steps"]}
    assert steps["V02"]["on_fail"].startswith("reclassify")
    assert steps["V04"]["strategy"] == "zs.rules.adaptive-strategy"
    assert "never replay" in steps["V04"]["on_fail"]


def test_core_skill_points_to_adaptive_rule():
    assert "zs.rules.adaptive-strategy" in read_text("skills/zero-scout/SKILL.md")
