from zero_scout.manifest import load_manifest
from zero_scout.validate import read_text

PRODUCT_NAMES = ("Codex", "Claude", "OpenCode", "Gemini")


def test_canonical_skill_is_agent_neutral():
    text = read_text("skills/zero-scout/SKILL.md")
    for name in PRODUCT_NAMES:
        assert name not in text


def test_canonical_rule_ids_are_stable():
    data = load_manifest()
    ids = {item["id"] for item in data["canonical"]}
    assert {
        "zs.core",
        "zs.rules.authorization",
        "zs.rules.validation",
        "zs.rules.evidence",
    } <= ids
