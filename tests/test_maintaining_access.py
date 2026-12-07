import pytest
import yaml

from helpers import copy_data, registered_ids, run_cli
from zero_scout.manifest import ROOT, load_manifest
from zero_scout.sessions import summarize, validate_sessions
from zero_scout.validate import read_text, validate

VALID_SESSIONS = {
    "generated_at": "2026-12-05T00:00:00Z",
    "authorization_ref": "engagement:example/postex",
    "sessions": [
        {
            "id": "AC001",
            "target_ref": "F001",
            "objective": "Confirm the validated boundary remains observable",
            "started_at": "2026-12-05T01:00:00Z",
            "expires_at": "2026-12-05T02:00:00Z",
            "status": "ended",
            "cleanup_owner": "client-contact",
            "approver_ref": "approval:example/001",
            "notes": "Not performed on production shared systems.",
        }
    ],
}


@pytest.fixture
def session_file(tmp_path):
    path = tmp_path / "sessions.yaml"
    path.write_text(yaml.safe_dump(VALID_SESSIONS), encoding="utf-8")
    return path


def copy_valid():
    return copy_data(VALID_SESSIONS)


def test_valid_session_inventory_passes():
    assert validate_sessions(VALID_SESSIONS) == []


def test_summary_counts_statuses():
    result = summarize(VALID_SESSIONS)
    assert "sessions=1" in result
    assert "ended=1" in result


def test_invalid_status_is_rejected():
    data = copy_valid()
    data["sessions"][0]["status"] = "persistent"
    assert any("status" in error for error in validate_sessions(data))


def test_duplicate_ids_and_technique_fields_are_rejected():
    data = copy_valid()
    data["sessions"].append(dict(data["sessions"][0]))
    data["sessions"][0]["backdoor"] = "not allowed"
    errors = validate_sessions(data)
    assert any("duplicate" in error for error in errors)
    assert any("forbidden" in error for error in errors)


def test_cleaned_requires_cleanup_ref():
    data = copy_valid()
    data["sessions"][0]["status"] = "cleaned"
    assert any("cleanup_ref" in error for error in validate_sessions(data))
    data["sessions"][0]["cleanup_ref"] = "P08:CLEAN001"
    assert validate_sessions(data) == []


def test_expiry_before_start_is_rejected():
    data = copy_valid()
    data["sessions"][0]["expires_at"] = "2026-12-05T00:00:00Z"
    assert any("expires_at" in error for error in validate_sessions(data))


def test_missing_top_level_authorization_is_rejected():
    errors = validate_sessions({"sessions": []})
    assert any("generated_at" in error for error in errors)
    assert any("authorization_ref" in error for error in errors)


def test_access_session_schema_is_registered_with_matching_template():
    data = load_manifest()
    entry = next(item for item in data["contracts"] if item["id"] == "zs.schema.access-session")
    assert (ROOT / entry["template"]).is_file()
    template = read_text(entry["template"])
    for field in entry["template_fields"]:
        assert "{" + field + "}" in template
    assert validate() == []


def test_phase_seven_is_optional_and_built():
    data = load_manifest()
    phase = next(item for item in data["phases"] if item["id"] == "P07")
    assert phase["status"] == "optional-available"
    assert phase["skill"] in registered_ids(data)
    assert phase["workflow"] in registered_ids(data)
    graph = yaml.safe_load(read_text("workflows/phase-graph.yaml"))
    p07 = next(item for item in graph["phases"] if item["id"] == "P07")
    assert p07["built"] is True
    assert "optional" in p07["status"]
    assert (ROOT / p07["entry"]).is_file()
    assert (ROOT / p07["workflow"]).is_file()


def test_maintaining_access_workflow_references_resolve():
    data = load_manifest()
    ids = registered_ids(data)
    workflow = yaml.safe_load(read_text("workflows/maintaining-access.yaml"))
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
        "M01", "M02", "M03", "M04", "M05"
    ]


def test_post_exploitation_rule_is_registered():
    data = load_manifest()
    assert "zs.rules.post-exploitation-scope" in registered_ids(data)
    text = read_text("skills/zero-scout/rules/POST-EXPLOITATION-SCOPE.md")
    assert "Never permitted" in text
    assert "Cleanup obligation" in text
    assert "P08" in text


def test_governance_reference_is_registered():
    data = load_manifest()
    entry = next(item for item in data["references"] if item["id"] == "zs.ref.postex.governance")
    text = read_text(entry["path"])
    assert "no technical persistence" in " ".join(text.split())
    assert "cleanup_ref" in text
    assert entry["id"] in registered_ids(data)


@pytest.mark.parametrize(
    "path",
    [
        "skills/zero-scout/phases/P07-maintaining-access.md",
        "skills/zero-scout/rules/POST-EXPLOITATION-SCOPE.md",
        "references/postex/ACCESS-GOVERNANCE.md",
    ],
)
def test_p07_canonical_files_contain_no_technique_recipes(path):
    text = read_text(path)
    normalized = " ".join(text.split()).lower()
    for executable_fence in ("```python", "```bash", "```sh", "```go", "```javascript", "```typescript"):
        assert executable_fence not in text
    assert any(term in normalized for term in ("persistence", "persistent mechanism"))


def test_access_tool_slot_is_contract_only():
    tools = yaml.safe_load(read_text("integrations/tools.yaml"))
    tool = next(item for item in tools["tools"] if item["id"] == "zs.tool.access")
    assert tool["status"] == "contract-only"
    assert (ROOT / tool["contract"]).is_file()
    assert tool["output_schema"] in registered_ids(load_manifest())


def test_cli_accepts_valid_sessions(session_file):
    result = run_cli("sessions", str(session_file))
    assert result.returncode == 0, result.stderr
    assert "ended=1" in result.stdout


def test_cli_rejects_invalid_sessions(tmp_path):
    path = tmp_path / "bad.yaml"
    path.write_text("sessions: []\n", encoding="utf-8")
    result = run_cli("sessions", str(path))
    assert result.returncode == 1
    assert "generated_at" in result.stderr
