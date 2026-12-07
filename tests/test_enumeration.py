import pytest
import yaml

from helpers import copy_data, registered_ids, run_cli
from zero_scout.manifest import ROOT, load_manifest
from zero_scout.schema_tools import validate_collection
from zero_scout.surfaces import summarize, validate_surface_map
from zero_scout.validate import read_text, validate

VALID_SURFACE_MAP = {
    "generated_at": "2026-12-05T00:00:00Z",
    "inventory_ref": "inventory.yaml",
    "authorization_ref": "program-page:example",
    "surfaces": [
        {
            "id": "S001",
            "asset_id": "A001",
            "type": "path",
            "value": "/api/v1/users",
            "source": "active-authorized",
            "auth_required": True,
            "discovered_at": "2026-12-05T00:00:00Z",
            "method": "GET",
        }
    ],
}


@pytest.fixture
def surface_file(tmp_path):
    path = tmp_path / "surfaces.yaml"
    path.write_text(yaml.safe_dump(VALID_SURFACE_MAP), encoding="utf-8")
    return path


def copy_valid():
    return copy_data(VALID_SURFACE_MAP)


def test_valid_surface_map_passes():
    assert validate_surface_map(VALID_SURFACE_MAP) == []


def test_summary_counts_surface_types():
    result = summarize(VALID_SURFACE_MAP)
    assert "surfaces=1" in result
    assert "path=1" in result


def test_invalid_type_and_source_are_rejected():
    data = copy_valid()
    data["surfaces"][0]["type"] = "unsupported"
    data["surfaces"][0]["source"] = "magic"
    errors = validate_surface_map(data)
    assert any("type" in error for error in errors)
    assert any("source" in error for error in errors)


def test_duplicate_ids_are_rejected():
    data = copy_valid()
    data["surfaces"].append(dict(data["surfaces"][0]))
    assert any("duplicate" in error for error in validate_surface_map(data))


def test_forbidden_fields_are_rejected():
    data = copy_valid()
    data["surfaces"][0]["token"] = "secret"
    assert any("forbidden" in error for error in validate_surface_map(data))


def test_auth_required_must_be_boolean():
    data = copy_valid()
    data["surfaces"][0]["auth_required"] = "yes"
    assert any("boolean" in error for error in validate_surface_map(data))


def test_false_auth_required_is_valid():
    data = copy_valid()
    data["surfaces"][0]["auth_required"] = False
    assert validate_surface_map(data) == []


def test_active_source_requires_authorization_ref():
    data = copy_valid()
    del data["authorization_ref"]
    errors = validate_surface_map(data)
    assert any("authorization_ref" in error for error in errors)


def test_missing_top_level_fields_are_rejected():
    errors = validate_surface_map({"surfaces": []})
    assert any("inventory_ref" in error for error in errors)
    assert any("authorization_ref" in error for error in errors)


def test_generic_validator_is_shared():
    schema = {
        "top_level_required": ["items"],
        "item_required": ["id", "kind"],
        "enums": {"kind": ["a", "b"]},
    }
    data = {"items": [{"id": "X", "kind": "a"}]}
    assert validate_collection(data, schema, item_key="items", required_key="item_required") == []
    data["items"].append({"id": "X", "kind": "c"})
    errors = validate_collection(data, schema, item_key="items", required_key="item_required")
    assert any("duplicate" in error for error in errors)
    assert any("kind" in error for error in errors)


def test_surface_schema_is_registered_with_matching_template():
    data = load_manifest()
    entry = next(item for item in data["contracts"] if item["id"] == "zs.schema.surface")
    assert (ROOT / entry["template"]).is_file()
    template = read_text(entry["template"])
    for field in entry["template_fields"]:
        assert "{" + field + "}" in template
    assert validate() == []


def test_phase_three_is_available_with_entry_points():
    data = load_manifest()
    phase = next(item for item in data["phases"] if item["id"] == "P03")
    assert phase["status"] == "available"
    assert phase["skill"] in registered_ids(data)
    assert phase["workflow"] in registered_ids(data)
    graph = yaml.safe_load(read_text("workflows/phase-graph.yaml"))
    p03 = next(item for item in graph["phases"] if item["id"] == "P03")
    assert p03["built"] is True
    assert (ROOT / p03["entry"]).is_file()
    assert (ROOT / p03["workflow"]).is_file()


def test_enumeration_workflow_references_resolve():
    data = load_manifest()
    ids = registered_ids(data)
    workflow = yaml.safe_load(read_text("workflows/enumeration.yaml"))
    assert workflow["skill"] in ids
    for identifier in workflow["rules"]:
        assert identifier in ids
    for step in workflow["steps"]:
        for identifier in step.get("rules", []) + step.get("references", []):
            assert identifier in ids
        if "schema" in step:
            assert step["schema"] in ids
    assert [step["id"] for step in workflow["steps"]] == [
        "E01", "E02", "E03", "E04", "E05", "E06"
    ]


def test_enumeration_skill_is_canonical_and_agent_neutral():
    contract = yaml.safe_load(read_text(".agents/contracts/skill-contract.yaml"))
    text = read_text("skills/zero-scout/phases/P03-enumeration.md")
    assert "id: zs.phase.enumeration" in text
    for name in ("Codex", "Claude", "OpenCode", "Gemini"):
        assert name not in text
    headings = sum(1 for line in text.splitlines() if line.startswith("## "))
    assert headings >= contract["minimum_level2_headings"]


def test_enumeration_tool_slots_are_contract_only():
    tools = yaml.safe_load(read_text("integrations/tools.yaml"))
    ids = registered_ids(load_manifest())
    for tool_id in ("zs.tool.enumerate", "zs.tool.scanner"):
        tool = next(item for item in tools["tools"] if item["id"] == tool_id)
        assert tool["status"] == "contract-only"
        assert (ROOT / tool["contract"]).is_file()
        assert tool["output_schema"] in ids


def test_cli_accepts_valid_surface_map(surface_file):
    result = run_cli("surfaces", str(surface_file))
    assert result.returncode == 0, result.stderr
    assert "path=1" in result.stdout


def test_cli_rejects_invalid_surface_map(tmp_path):
    path = tmp_path / "bad.yaml"
    path.write_text("surfaces: []\n", encoding="utf-8")
    result = run_cli("surfaces", str(path))
    assert result.returncode == 1
    assert "generated_at" in result.stderr
