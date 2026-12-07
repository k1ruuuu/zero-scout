import pytest
import yaml

from helpers import copy_data, registered_ids, run_cli
from zero_scout.assets import summarize, validate_inventory
from zero_scout.manifest import ROOT, load_manifest
from zero_scout.validate import read_text, validate

VALID_INVENTORY = {
    "generated_at": "2026-12-05T00:00:00Z",
    "scope_reference": "program-page:example",
    "assets": [
        {
            "id": "A001",
            "type": "domain",
            "value": "example.test",
            "source": "program-page",
            "scope_status": "in-scope",
            "owner_confidence": "confirmed",
            "discovered_at": "2026-12-05T00:00:00Z",
            "notes": "seeded from written scope",
        }
    ],
}


@pytest.fixture
def inventory_file(tmp_path):
    path = tmp_path / "inventory.yaml"
    path.write_text(yaml.safe_dump(VALID_INVENTORY), encoding="utf-8")
    return path


def test_valid_inventory_passes():
    assert validate_inventory(VALID_INVENTORY) == []


def test_summary_counts_scope_statuses():
    assert "assets=1" in summarize(VALID_INVENTORY)
    assert "in-scope=1" in summarize(VALID_INVENTORY)


def test_invalid_enum_and_scope_are_rejected():
    data = copy_data(VALID_INVENTORY)
    data["assets"][0]["type"] = "unsupported"
    data["assets"][0]["owner_confidence"] = "unrelated"
    errors = validate_inventory(data)
    assert any("type" in error for error in errors)
    assert any("ownership" in error for error in errors)


def test_duplicate_ids_are_rejected():
    data = copy_data(VALID_INVENTORY)
    data["assets"].append(dict(data["assets"][0]))
    assert any("duplicate" in error for error in validate_inventory(data))


def test_forbidden_fields_are_rejected():
    data = copy_data(VALID_INVENTORY)
    data["assets"][0]["cookie"] = "session=secret"
    assert any("forbidden" in error for error in validate_inventory(data))


def test_missing_top_level_fields_are_rejected():
    assert any("scope_reference" in error for error in validate_inventory({"assets": []}))


def test_asset_schema_is_registered_with_matching_template():
    data = load_manifest()
    entry = next(item for item in data["contracts"] if item["id"] == "zs.schema.asset")
    assert (ROOT / entry["template"]).is_file()
    template = read_text(entry["template"])
    for field in entry["template_fields"]:
        assert "{" + field + "}" in template
    assert validate() == []


def test_phase_two_is_available_with_entry_points():
    data = load_manifest()
    phase = next(item for item in data["phases"] if item["id"] == "P02")
    assert phase["status"] == "available"
    assert phase["skill"] in registered_ids(data)
    assert phase["workflow"] in registered_ids(data)
    graph = yaml.safe_load(read_text("workflows/phase-graph.yaml"))
    p02 = next(item for item in graph["phases"] if item["id"] == "P02")
    assert p02["built"] is True
    assert (ROOT / p02["entry"]).is_file()
    assert (ROOT / p02["workflow"]).is_file()


def test_recon_workflow_references_resolve():
    data = load_manifest()
    ids = registered_ids(data)
    workflow = yaml.safe_load(read_text("workflows/recon.yaml"))
    assert workflow["skill"] in ids
    for identifier in workflow["rules"]:
        assert identifier in ids
    for step in workflow["steps"]:
        for identifier in step.get("rules", []) + step.get("references", []):
            assert identifier in ids
        if "schema" in step:
            assert step["schema"] in ids
    assert [step["id"] for step in workflow["steps"]] == [
        "R01", "R02", "R03", "R04", "R05", "R06"
    ]


def test_recon_skill_is_canonical_and_agent_neutral():
    contract = yaml.safe_load(read_text(".agents/contracts/skill-contract.yaml"))
    text = read_text("skills/zero-scout/phases/P02-reconnaissance.md")
    assert "id: zs.phase.recon" in text
    for name in ("Codex", "Claude", "OpenCode", "Gemini"):
        assert name not in text
    headings = sum(1 for line in text.splitlines() if line.startswith("## "))
    assert headings >= contract["minimum_level2_headings"]


def test_tool_slot_is_contract_only():
    tools = yaml.safe_load(read_text("integrations/tools.yaml"))
    recon = next(item for item in tools["tools"] if item["id"] == "zs.tool.recon")
    assert recon["status"] == "contract-only"
    assert (ROOT / recon["contract"]).is_file()
    assert recon["output_schema"] in registered_ids(load_manifest())


def test_cli_accepts_valid_inventory(inventory_file):
    result = run_cli("assets", str(inventory_file))
    assert result.returncode == 0, result.stderr
    assert "in-scope=1" in result.stdout


def test_cli_rejects_invalid_inventory(tmp_path):
    path = tmp_path / "bad.yaml"
    path.write_text("assets: []\n", encoding="utf-8")
    result = run_cli("assets", str(path))
    assert result.returncode == 1
    assert "generated_at" in result.stderr
