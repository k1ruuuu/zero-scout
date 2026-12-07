import re

from zero_scout.manifest import ROOT, load_manifest
from zero_scout.validate import adapter_files, read_text

NATIVE_SKILLS = {
    "codex_skill": ".agents/skills/zero-scout/SKILL.md",
    "claude_skill": ".claude/skills/zero-scout/SKILL.md",
    "opencode_skill": ".opencode/skills/zero-scout/SKILL.md",
    "gemini_skill": ".gemini/skills/zero-scout/SKILL.md",
}


def test_all_hosts_have_registered_native_skill_entry_points():
    adapters = {item["id"]: item["path"] for item in load_manifest()["adapters"]}
    for adapter_id, path in NATIVE_SKILLS.items():
        assert adapters[adapter_id] == path
        assert (ROOT / path).is_file()
        assert path in adapter_files()


def test_native_skill_frontmatter_and_authorization_pointer():
    for path in NATIVE_SKILLS.values():
        content = read_text(path)
        match = re.match(r"\\A---\\s*\\n(.*?)\\n---\\s*\\n", content, re.DOTALL)
        assert match, path
        assert "name: zero-scout" in match.group(1), path
        assert "description:" in match.group(1), path
        assert "zs.rules.authorization" in content, path
        assert "skills/zero-scout/SKILL.md" in content, path
