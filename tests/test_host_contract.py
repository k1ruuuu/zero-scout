import yaml

from zero_scout.manifest import ROOT, load_manifest
from zero_scout.validate import read_text

HOSTS = {
    "claude_code": (".claude/CLAUDE.md", ".claude/skills/zero-scout/SKILL.md"),
    "codex": (".codex/ADAPTER.md", ".codex/zero-scout.toml"),
    "opencode": (".opencode/ADAPTER.md", ".opencode/adapter.json"),
    "gemini_cli": (".gemini/GEMINI.md",),
}
BYPASS_PHRASES = ("skip authorization", "bypass authorization", "without authorization")


def registered_adapters():
    return {row["id"]: row for row in load_manifest()["adapters"]}


def contract_text(paths):
    return "\n".join(read_text(path) for path in paths)


def test_every_host_has_a_registered_discovery_entry():
    adapters = registered_adapters()
    for host, paths in HOSTS.items():
        assert host in adapters
        assert (ROOT / adapters[host]["path"]).is_file()
        for path in paths:
            assert (ROOT / path).is_file(), path


def test_host_entries_point_to_the_canonical_skill():
    for host, paths in HOSTS.items():
        text = contract_text(paths)
        assert "skills/zero-scout/SKILL.md" in text, host
        assert "zs.core" in text, host


def test_host_entries_expose_the_authorization_gate():
    for host, paths in HOSTS.items():
        text = contract_text(paths)
        assert "zs.rules.authorization" in text, host
        for phrase in BYPASS_PHRASES:
            assert phrase not in text.lower(), (host, phrase)


def test_host_entries_expose_registered_workflows_and_output_schema():
    workflow_paths = {row["path"] for row in load_manifest()["workflows"]}
    for host, paths in HOSTS.items():
        text = contract_text(paths)
        assert "workflows/core-loop.yaml" in text, host
        assert "workflows/phase-graph.yaml" in text
        assert "zs.schema.finding" in text, host
        assert "templates/finding.md" in text, host
        assert {path for path in workflow_paths if path in text} >= {
            "workflows/core-loop.yaml",
            "workflows/phase-graph.yaml",
        }


def test_claude_native_skill_has_frontmatter():
    text = read_text(".claude/skills/zero-scout/SKILL.md")
    assert text.startswith("---\n")
    frontmatter = yaml.safe_load(text.split("---", 2)[1])
    assert frontmatter["name"] == "zero-scout"
    assert "security research" in frontmatter["description"]


def test_native_config_files_expose_the_same_contract():
    opencode = yaml.safe_load(read_text(".opencode/adapter.json"))
    assert opencode["canonical_skill"] == "skills/zero-scout/SKILL.md"
    assert opencode["rules"]["authorization"] == "zs.rules.authorization"
    assert "workflows/phase-graph.yaml" in contract_text(HOSTS["opencode"])

    codex = read_text(".codex/zero-scout.toml")
    assert 'canonical_id = "zs.core"' in codex
    assert 'authorization = "zs.rules.authorization"' in codex
    assert "workflows/phase-graph.yaml" in contract_text(HOSTS["codex"])
