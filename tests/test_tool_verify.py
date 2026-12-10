import yaml

from helpers import run_cli
from zero_scout.tool_verify import verify_release_declarations
from zero_scout.validate import read_text


def declaration():
    return yaml.safe_load(read_text("resources/local-fixtures/tool-release-example.yaml"))


def test_valid_owner_declaration_passes():
    result = verify_release_declarations(declaration())
    assert result["status"] == "owner-declaration-checked"
    assert result["verified_ids"] == ["nmap"]
    assert result["network_access"] is False
    assert result["authorization_granted"] is False


def test_unknown_tool_and_bad_digest_are_rejected():
    data = declaration()
    data["records"][0]["id"] = "not-in-catalog"
    assert verify_release_declarations(data)["status"] == "rejected"

    data = declaration()
    data["records"][0]["digest"] = "xyz"
    result = verify_release_declarations(data)
    assert result["status"] == "rejected"
    assert any("digest" in error for error in result["errors"])


def test_naive_timestamp_is_rejected():
    data = declaration()
    data["records"][0]["reviewed_at"] = "2026-12-10"
    assert verify_release_declarations(data)["status"] == "rejected"


def test_cli_tools_verify(tmp_path):
    source = tmp_path / "release.yaml"
    source.write_text(yaml.safe_dump(declaration()), encoding="utf-8")
    result = run_cli("tools-verify", str(source))
    assert result.returncode == 0, result.stderr
    assert "nmap" in result.stdout
