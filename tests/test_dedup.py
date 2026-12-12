import json

import yaml

from helpers import copy_data, run_cli
from zero_scout.dedup import deduplicate, fingerprints
from zero_scout.manifest import load_manifest
from zero_scout.validate import read_text

DIGEST_A = "a" * 64
DIGEST_B = "b" * 64
VALID = {
    "generated_at": "2026-12-06T00:00:00Z",
    "authorization_ref": "program-page:example",
    "records": [
        {
            "id": "F001",
            "component": "export-service",
            "endpoint": "/api/v1/users/{id}/export",
            "root_cause": "missing object ownership check",
            "class": "IDOR / BOLA",
            "evidence_digests": [DIGEST_A],
        },
        {
            "id": "F002",
            "component": "export-service",
            "endpoint": "/api/v1/users/{id}/export",
            "root_cause": "missing object ownership check",
            "class": "IDOR / BOLA",
            "evidence_digests": [DIGEST_A],
        },
        {
            "id": "F003",
            "component": "export-service",
            "endpoint": "/api/v1/users/{id}/export",
            "root_cause": "missing object ownership check",
            "class": "IDOR / BOLA",
            "evidence_digests": [DIGEST_B],
        },
    ],
}


def test_fingerprints_are_stable_and_separate():
    first = fingerprints(VALID["records"][0])
    assert first == fingerprints(copy_data(VALID)["records"][0])
    assert first["root_fingerprint"] != first["evidence_fingerprint"]
    assert first["root_fingerprint"] == fingerprints(VALID["records"][2])["root_fingerprint"]
    assert first["evidence_fingerprint"] != fingerprints(VALID["records"][2])["evidence_fingerprint"]


def test_duplicates_are_flagged_for_review_not_merged():
    errors, result = deduplicate(VALID)
    assert errors == []
    assert result["possible_duplicates"] == [["F001", "F002", "F003"]]
    assert result["decision"] == "human review required"
    assert len(result["records"]) == 3


def test_invalid_digest_is_rejected():
    data = copy_data(VALID)
    data["records"][0]["evidence_digests"] = ["not-a-digest"]
    errors, _ = deduplicate(data)
    assert any("SHA-256" in error for error in errors)


def test_schema_template_and_rule_are_registered():
    data = load_manifest()
    entry = next(item for item in data["contracts"] if item["id"] == "zs.schema.dedup")
    template = read_text(entry["template"])
    for field in entry["template_fields"]:
        assert "{" + field + "}" in template
    assert "zs.rules.finding-dedup" in {row["id"] for row in data["canonical"]}
    rule = read_text("skills/zero-scout/rules/FINDING-DEDUP.md")
    assert "Auto-closing a finding from a fingerprint match" in rule


def test_cli_dedup(tmp_path):
    source = tmp_path / "dedup.yaml"
    source.write_text(yaml.safe_dump(VALID), encoding="utf-8")
    result = run_cli("dedup", str(source))
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["possible_duplicates"] == [["F001", "F002", "F003"]]
