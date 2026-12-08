import yaml

from helpers import run_cli
from zero_scout.manifest import load_manifest
from zero_scout.validate import load_yaml_file, read_text
from zero_scout.versions import audit_versions


def test_all_registered_components_have_supported_versions():
    errors, rows = audit_versions()
    assert errors == []
    assert any(row[0] == "zs.core" for row in rows)
    assert any(row[0] == "gemini_cli" for row in rows)


def test_unsupported_component_version_is_rejected(monkeypatch):
    from zero_scout import versions

    original = versions.load_manifest

    def broken_manifest():
        data = original()
        data["version"] = "9.9.9"
        return data

    monkeypatch.setattr(versions, "load_manifest", broken_manifest)
    assert any("schema_version" in error for error in audit_versions()[0]) is False
    data = original()
    data["schema_version"] = 99
    monkeypatch.setattr(versions, "load_manifest", lambda: data)
    assert any("schema_version" in error for error in audit_versions()[0])


def test_contract_declares_explicit_version_sets():
    contract = load_yaml_file(".agents/contracts/version-contract.yaml")
    assert contract["schema_version"] == 1
    for key in ("canonical_versions", "adapter_versions", "workflow_versions", "reference_versions", "contract_versions"):
        assert contract["policy"][key]
    assert "zs.contract.version" in {row["id"] for row in load_manifest()["contracts"]}


def test_cli_versions():
    result = run_cli("versions")
    assert result.returncode == 0, result.stderr
    assert "zs.core" in result.stdout
