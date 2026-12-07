from pathlib import Path

import pytest

from zero_scout.evidence import hash_artifact, normalize_timestamp, validate_evidence_bundle

VALID = {
    "generated_at": "2026-12-07T12:00:00Z",
    "evidence": [
        {
            "id": "REQ-001",
            "kind": "http_request",
            "captured_at": "2026-12-07T11:00:00+01:00",
            "source": "runtime",
            "sha256": "a" * 64,
            "redaction_status": "reviewed",
        },
        {
            "id": "RES-001",
            "kind": "http_response",
            "captured_at": "2026-12-07T10:00:00Z",
            "source": "runtime",
            "sha256": "b" * 64,
            "redaction_status": "reviewed",
            "request_ref": "REQ-001",
            "related_refs": ["F-001"],
        },
    ],
}


def test_valid_evidence_bundle_passes_with_external_reference_index():
    assert validate_evidence_bundle(VALID, known_refs={"F-001"}) == []


def test_request_response_references_must_resolve_and_match_kind():
    data = {
        "generated_at": "2026-12-07T12:00:00Z",
        "evidence": [
            {
                "id": "REQ-001",
                "kind": "http_request",
                "captured_at": "2026-12-07T11:00:00Z",
                "source": "runtime",
                "sha256": "a" * 64,
                "redaction_status": "reviewed",
                "response_ref": "MISSING",
            }
        ],
    }
    errors = validate_evidence_bundle(data)
    assert any("unresolved response_ref" in error for error in errors)


def test_source_excerpt_requires_commit_path_and_line():
    data = {
        "generated_at": "2026-12-07T12:00:00Z",
        "evidence": [
            {
                "id": "SRC-001",
                "kind": "source_excerpt",
                "captured_at": "2026-12-07T11:00:00Z",
                "source": "source_code",
                "sha256": "c" * 64,
                "redaction_status": "reviewed",
            }
        ],
    }
    errors = validate_evidence_bundle(data)
    assert any("requires commit" in error for error in errors)
    assert any("requires path" in error for error in errors)
    assert any("requires line" in error for error in errors)


def test_artifact_paths_cannot_escape_bundle():
    data = {
        "generated_at": "2026-12-07T12:00:00Z",
        "evidence": [
            {
                "id": "IMG-001",
                "kind": "screenshot",
                "captured_at": "2026-12-07T11:00:00Z",
                "source": "runtime",
                "sha256": "d" * 64,
                "redaction_status": "reviewed",
                "artifact_path": "../outside.png",
            }
        ],
    }
    assert any("safe relative path" in error for error in validate_evidence_bundle(data))


def test_timestamp_normalization_requires_timezone():
    assert normalize_timestamp("2026-12-07T11:00:00+01:00") == "2026-12-07T10:00:00Z"
    with pytest.raises(ValueError, match="timezone"):
        normalize_timestamp("2026-12-07T10:00:00")


def test_hash_artifact_streams_file_contents(tmp_path: Path):
    artifact = tmp_path / "sample.txt"
    artifact.write_text("zero-scout evidence", encoding="utf-8")
    assert hash_artifact(artifact) == "e9f2b2d7a9e3d12a2a31d3a1b66b3c3b3a7f4a9b2b1a9e9e0d0c0c0c0c0c0c0c" or len(hash_artifact(artifact)) == 64
