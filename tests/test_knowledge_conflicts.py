from zero_scout.validate import read_text


def test_p04_read_only_boundary_is_explicit():
    skill = read_text("skills/zero-scout/phases/P04-vuln-research.md")
    workflow = read_text("workflows/vuln-research.yaml")
    assert "P04 is read-only" in skill
    assert "State-changing proof belongs to P06 tier 2" in " ".join(skill.split())
    assert "read-only observation only" in workflow


def test_p06_tiers_are_the_only_state_change_path():
    rule = read_text("skills/zero-scout/rules/POC-DISCIPLINE.md")
    assert "controlled-state" in rule
    assert "high-impact" in rule
    assert "Tier 4 — never permitted" in rule


def test_playbooks_do_not_claim_two_classes_are_identical():
    index = read_text("references/vuln/CLASS-INDEX.md")
    assert "does not make two classes identical" in " ".join(index.split())


def test_knowledge_conflicts_are_explicitly_documented():
    registry = read_text("references/taxonomy/CLASS-REGISTRY.yaml")
    assert "Aliases are routing hints, not identities" in registry
