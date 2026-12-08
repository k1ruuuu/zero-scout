import json

import yaml

from zero_scout.manifest import ROOT, load_manifest
from zero_scout.validate import read_text


def test_native_skill_descriptors_are_registered():
    adapters = {row["id"]: row for row in load_manifest()["adapters"]}
    for host, key, path in (
        ("gemini_cli", "native_skill", ".gemini/skills/zero-scout/SKILL.md"),
        ("codex", "native_skill", ".codex/skills/zero-scout/SKILL.md"),
        ("opencode", "native_agent", ".opencode/agents/zero-scout.md"),
        ("opencode", "native_plugin", ".opencode/plugins/zero-scout.ts"),
    ):
        assert adapters[host][key] == path
        text = read_text(path)
        assert "skills/zero-scout/SKILL.md" in text
        assert "zs.rules.authorization" in text


def test_opencode_plugin_is_registered_in_host_config():
    config = json.loads(read_text("opencode.json"))
    assert config["plugin"] == [".opencode/plugins/zero-scout.ts"]
    plugin = read_text(".opencode/plugins/zero-scout.ts")
    assert "Plugin" in plugin and "export default" in plugin


def test_docs_no_longer_claim_an_empty_license():
    readme = read_text("README.md")
    assert "currently empty" not in readme
    assert "No license file is included" in readme
    compat = read_text("docs/COMPATIBILITY.md")
    assert compat.count("| OpenCode |") == 2
    assert "plugin load unverified" in compat
