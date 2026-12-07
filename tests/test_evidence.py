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
    assert hash_artifact(artifact) == "78566963b31cafa76556d3161472bdbff07f81793d693ff40e884079a6438d29"



def test_bundle_root_verifies_artifact_hash(tmp_path: Path):
    artifact = tmp_path / "request.txt"
    artifact.write_text("request body", encoding="utf-8")
    record = {
        "generated_at": "2026-12-07T12:00:00Z",
        "evidence": [{
            "id": "REQ-LOCAL",
            "kind": "http_request",
            "captured_at": "2026-12-07T11:00:00Z",
            "source": "runtime",
            "sha256": hash_artifact(artifact),
            "redaction_status": "reviewed",
            "artifact_path": "request.txt",
        }],
    }
    assert validate_evidence_bundle(record, bundle_root=tmp_path) == []
    artifact.write_text("modified request body", encoding="utf-8")
    assert any("does not match artifact bytes" in error for error in validate_evidence_bundle(record, bundle_root=tmp_path))


def test_windows_absolute_artifact_path_is_rejected():
    record = {
        "generated_at": "2026-12-07T12:00:00Z",
        "evidence": [{
            "id": "IMG-LOCAL",
            "kind": "screenshot",
            "captured_at": "2026-12-07T11:00:00Z",
            "source": "runtime",
            "sha256": "e" * 64,
            "redaction_status": "reviewed",
            "artifact_path": r"C:\\secrets\\capture.png",
        }],
    }
    assert any("safe relative path" in error for error in validate_evidence_bundle(record))
