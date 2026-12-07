from zero_scout.validate import adapter_files, load_yaml_file, read_text

POINTER = "skills/zero-scout/SKILL.md"
PRODUCT_NAMES = ("Codex", "Claude", "OpenCode", "Gemini")


def test_adapters_are_thin():
    contract = load_yaml_file(".agents/contracts/adapter-contract.yaml")
    for relative_path in adapter_files():
        text = read_text(relative_path)
        for fragment in contract["forbidden_canonical_fragments"]:
            assert fragment not in text, f"{relative_path} copied canonical text"


def test_adapter_line_limit():
    contract = load_yaml_file(".agents/contracts/adapter-contract.yaml")
    for relative_path in adapter_files():
        if relative_path.endswith(".md"):
            assert len(read_text(relative_path).splitlines()) <= contract["max_lines"]


def test_adapter_files_point_to_canonical_skill():
    for relative_path in adapter_files():
        if relative_path.endswith((".md", ".json", ".toml", ".ts")):
            assert POINTER in read_text(relative_path), relative_path


def test_canonical_skill_is_agent_neutral():
    text = read_text("skills/zero-scout/SKILL.md")
    for name in PRODUCT_NAMES:
        assert name not in text


def test_canonical_rule_ids_are_stable():
    from zero_scout.manifest import load_manifest

    data = load_manifest()
    ids = {item["id"] for item in data["canonical"]}
    assert {
        "zs.core",
        "zs.rules.authorization",
        "zs.rules.validation",
        "zs.rules.evidence",
    } <= ids
