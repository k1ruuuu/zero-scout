import pytest
import yaml

from helpers import copy_data, registered_ids, run_cli
from zero_scout.cleanups import summarize, validate_cleanups
from zero_scout.manifest import ROOT, load_manifest
from zero_scout.validate import read_text, validate

VALID_CLEANUPS = {
    "generated_at": "2026-12-05T00:00:00Z",
    "authorization_ref": "engagement:example/postex",
    "cleanups": [
        {
            "id": "CL001",
            "session_ref": "AC001",
            "cleanup_owner": "client-contact",
            "verification_method": "read-back check",
            "status": "verified",
            "completed_at": "2026-12-05T03:00:00Z",
            "verification_ref": "owner:confirm/001",
            "artifacts_removed": ["test account t_user"],
            "notes": "No logs or evidence were altered.",
            "next_action": "Hand to P09",
        }
    ],
}


@pytest.fixture
def cleanup_file(tmp_path):
    path = tmp_path / "cleanups.yaml"
    path.write_text(yaml.safe_dump(VALID_CLEANUPS), encoding="utf-8")
    return path


def copy_valid():
    return copy_data(VALID_CLEANUPS)


def test_valid_cleanup_inventory_passes():
    assert validate_cleanups(VALID_CLEANUPS) == []


def test_summary_counts_statuses():
    result = summarize(VALID_CLEANUPS)
    assert "cleanups=1" in result
    assert "verified=1" in result


def test_verified_requires_completion_and_verification_ref():
    data = copy_valid()
    del data["cleanups"][0]["completed_at"]
    del data["cleanups"][0]["verification_ref"]
    errors = validate_cleanups(data)
    assert any("completed_at" in error for error in errors)
    assert any("verification_ref" in error for error in errors)


def test_failed_requires_a_reason():
    data = copy_valid()
    data["cleanups"][0]["status"] = "failed"
    del data["cleanups"][0]["notes"]
    assert any("reason" in error for error in validate_cleanups(data))
    data["cleanups"][0]["notes"] = "owner could not verify removal"
    assert validate_cleanups(data) == []


def test_invalid_status_is_rejected():
    data = copy_valid()
    data["cleanups"][0]["status"] = "hidden"
    assert any("status" in error for error in validate_cleanups(data))


def test_duplicate_ids_and_anti_forensic_fields_are_rejected():
    data = copy_valid()
    data["cleanups"].append(dict(data["cleanups"][0]))
    data["cleanups"][0]["delete_logs"] = True
    errors = validate_cleanups(data)
    assert any("duplicate" in error for error in errors)
    assert any("forbidden" in error for error in errors)


def test_missing_top_level_fields_are_rejected():
    errors = validate_cleanups({"cleanups": []})
    assert any("generated_at" in error for error in errors)
    assert any("authorization_ref" in error for error in errors)


def test_cleanup_schema_is_registered_with_matching_template():
    data = load_manifest()
    entry = next(item for item in data["contracts"] if item["id"] == "zs.schema.cleanup-record")
    assert (ROOT / entry["template"]).is_file()
    template = read_text(entry["template"])
    for field in entry["template_fields"]:
        assert "{" + field + "}" in template
    assert validate() == []


def test_phase_eight_is_optional_and_built():
    data = load_manifest()
    phase = next(item for item in data["phases"] if item["id"] == "P08")
    assert phase["status"] == "optional-available"
    assert phase["skill"] in registered_ids(data)
    assert phase["workflow"] in registered_ids(data)
    graph = yaml.safe_load(read_text("workflows/phase-graph.yaml"))
    p08 = next(item for item in graph["phases"] if item["id"] == "P08")
    assert p08["built"] is True
    assert "optional" in p08["status"]
    assert (ROOT / p08["entry"]).is_file()
    assert (ROOT / p08["workflow"]).is_file()


def test_cleanup_workflow_references_resolve():
    data = load_manifest()
    ids = registered_ids(data)
    workflow = yaml.safe_load(read_text("workflows/cleanup.yaml"))
    assert workflow["optional"] is True
    assert workflow["skill"] in ids
    assert workflow["schema"] in ids
    for identifier in workflow["rules"]:
        assert identifier in ids
    for step in workflow["steps"]:
        for identifier in step.get("rules", []) + step.get("references", []):
            assert identifier in ids
        if "schema" in step:
            assert step["schema"] in ids
    assert [step["id"] for step in workflow["steps"]] == [
        "C01", "C02", "C03", "C04", "C05"
    ]


def test_cleanup_integrity_rule_is_registered():
    data = load_manifest()
    assert "zs.rules.cleanup-integrity" in registered_ids(data)
    text = read_text("skills/zero-scout/rules/CLEANUP-INTEGRITY.md")
    assert "Never permitted" in text
    assert "verification_ref" in text
    assert "P07" not in text or "cleaned" in text


def test_verification_reference_is_registered():
    data = load_manifest()
    entry = next(item for item in data["references"] if item["id"] == "zs.ref.cleanup.verification")
    text = read_text(entry["path"])
    assert "anti-forensic" in text
    assert "verification_ref" in text
    assert entry["id"] in registered_ids(data)


@pytest.mark.parametrize(
    ("path", "marker"),
    [
        ("skills/zero-scout/phases/P08-cleanup-verification.md", "no log deletion"),
        ("skills/zero-scout/rules/CLEANUP-INTEGRITY.md", "Deleting, truncating, or editing logs"),
        ("references/cleanup/CLEANUP-VERIFICATION.md", "Do not delete or edit logs"),
    ],
)
def test_p08_canonical_files_contain_no_anti_forensics(path, marker):
    text = read_text(path)
    normalized = " ".join(text.split()).replace("*", "")
    assert marker in normalized
    for executable_fence in ("```python", "```bash", "```sh", "```go", "```javascript"):
        assert executable_fence not in text


def test_cleanup_ref_links_back_to_p07_sessions():
    session_schema = yaml.safe_load(read_text(".agents/contracts/access-session-schema.yaml"))
    assert "cleanup_ref" in session_schema["session_optional"]
    phase = read_text("skills/zero-scout/phases/P07-maintaining-access.md")
    assert "cleanup_ref" in phase


def test_cleanup_tool_slot_is_contract_only():
    tools = yaml.safe_load(read_text("integrations/tools.yaml"))
    tool = next(item for item in tools["tools"] if item["id"] == "zs.tool.cleanup")
    assert tool["status"] == "contract-only"
    assert (ROOT / tool["contract"]).is_file()
    assert tool["output_schema"] in registered_ids(load_manifest())


def test_cli_accepts_valid_cleanups(cleanup_file):
    result = run_cli("cleanups", str(cleanup_file))
    assert result.returncode == 0, result.stderr
    assert "verified=1" in result.stdout


def test_cli_rejects_invalid_cleanups(tmp_path):
    path = tmp_path / "bad.yaml"
    path.write_text("cleanups: []\n", encoding="utf-8")
    result = run_cli("cleanups", str(path))
    assert result.returncode == 1
    assert "generated_at" in result.stderr
