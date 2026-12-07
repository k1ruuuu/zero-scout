import json
import tomllib

import yaml

from helpers import run_cli
from zero_scout.manifest import ROOT, load_manifest
from zero_scout.validate import adapter_files, read_text, validate


def test_gemini_adapter_is_registered_and_thin():
    data = load_manifest()
    gemini = next(item for item in data["adapters"] if item["id"] == "gemini_cli")
    assert gemini["path"] == ".gemini/GEMINI.md"
    assert (ROOT / gemini["path"]).is_file()
    assert ".gemini/GEMINI.md" in adapter_files()
    text = read_text(gemini["path"])
    assert "skills/zero-scout/SKILL.md" in text
    assert "zs.core" in text
    assert "zs.rules.authorization" in text


def test_native_json_and_toml_adapters_parse():
    opencode = json.loads(read_text(".opencode/adapter.json"))
    assert opencode["canonical_id"] == "zs.core"
    assert opencode["canonical_skill"] == "skills/zero-scout/SKILL.md"

    codex = tomllib.loads(read_text(".codex/zero-scout.toml"))
    assert codex["zero-scout"]["canonical_id"] == "zs.core"
    assert codex["zero-scout"]["canonical_skill"] == "skills/zero-scout/SKILL.md"


def test_phase_eleven_is_available_and_built():
    data = load_manifest()
    p11 = next(item for item in data["phases"] if item["id"] == "P11")
    assert p11["status"] == "available"
    assert (ROOT / p11["entry"]).is_file()

    graph = yaml.safe_load(read_text("workflows/phase-graph.yaml"))
    g11 = next(item for item in graph["phases"] if item["id"] == "P11")
    assert g11["built"] is True
    assert g11["status"] == "available"
    assert (ROOT / g11["entry"]).is_file()


def test_all_eleven_phases_are_built():
    graph = yaml.safe_load(read_text("workflows/phase-graph.yaml"))
    assert all(phase["built"] is True for phase in graph["phases"])
    assert validate() == []


def test_cli_adapters_lists_all_hosts():
    result = run_cli("adapters")
    assert result.returncode == 0, result.stderr
    for adapter_id in ("universal", "repository", "claude_code", "opencode", "codex", "gemini_cli"):
        assert adapter_id in result.stdout
