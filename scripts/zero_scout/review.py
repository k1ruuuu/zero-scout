from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Any

from .documents import VALIDATORS
from .schema_tools import inspect_structure, parse_timestamp

FORMAT_VERSION = 1
MAX_ARTIFACT_SIZE = 4 * 1024 * 1024
MAX_BUNDLE_SIZE = 32 * 1024 * 1024
DIGEST = re.compile(r"[a-f0-9]{64}")
COMMIT = re.compile(r"(?:[a-f0-9]{40}|[a-f0-9]{64})")
EVIDENCE_KINDS = ("request", "response", "source", "control", "validation")
DISPOSITIONS = (
    "actual-vulnerability", "expected-behavior", "configuration-issue",
    "scanner-false-positive", "insufficient-evidence", "duplicate-root-cause",
)


def require_text(row: dict, field: str) -> str:
    value = row.get(field)
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"'{field}' requires a nonempty string without surrounding whitespace")
    return value


def index_records(data: dict, key: str) -> dict[str, dict]:
    records = data.get(key, [])
    if not isinstance(records, list):
        raise ValueError(f"'{key}' must be a list")
    indexed = {}
    for record in records:
        if not isinstance(record, dict):
            raise ValueError(f"'{key}' entries must be mappings")
        identifier = require_text(record, "id")
        if identifier in indexed:
            raise ValueError(f"'{key}' has duplicate ID '{identifier}'")
        indexed[identifier] = record
    return indexed


def require_ref(row: dict, field: str, index: dict) -> str:
    identifier = require_text(row, field)
    if identifier not in index:
        raise ValueError(f"'{field}' points to unknown ID '{identifier}'")
    return identifier


def artifact_bytes(root: Path, name: str) -> bytes:
    relative = Path(name)
    if relative.is_absolute() or '..' in relative.parts or not relative.parts:
        raise ValueError(f"artifact must be a relative path inside the bundle: '{name}'")
    path = (root / relative).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"artifact is missing or outside the bundle: '{name}'")
    with path.open("rb") as handle:
        content = handle.read(MAX_ARTIFACT_SIZE + 1)
    if len(content) > MAX_ARTIFACT_SIZE:
        raise ValueError(f"artifact exceeds {MAX_ARTIFACT_SIZE} bytes: '{name}'")
    return content


def review_bundle(data: Any, root: Path, *, retained: dict[tuple[str, str, str], bytes] | None = None) -> tuple[dict, dict[str, bytes]]:
    if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data["schema_version"] != FORMAT_VERSION:
        raise ValueError(f"review bundle requires schema_version {FORMAT_VERSION}")
    errors = inspect_structure(data)
    if errors:
        raise ValueError("; ".join(errors))
    root = root.resolve()
    evidence = index_records(data, "evidence")
    reviews = index_records(data, "reviews")
    documents = data.get("documents", {})
    if not isinstance(documents, dict):
        raise ValueError("'documents' must be a mapping")
    indexes = validate_documents(documents)
    snapshots: dict[str, bytes] = {}
    normalized = []
    evidence_size = 0
    for identifier, record in evidence.items():
        kind = require_text(record, "kind")
        timestamp = parse_timestamp(record.get("timestamp"))
        digest = require_text(record, "sha256")
        if kind not in EVIDENCE_KINDS or timestamp is None or not DIGEST.fullmatch(digest):
            raise ValueError(f"{identifier}: invalid evidence kind, timestamp, or SHA-256")
        if kind == "response":
            request = require_ref(record, "request_ref", evidence)
            if evidence[request].get("kind") != "request":
                raise ValueError(f"{identifier}: request_ref must refer to request evidence")
            request_time = parse_timestamp(evidence[request].get("timestamp"))
            if request_time is None or timestamp < request_time:
                raise ValueError(f"{identifier}: response precedes its request")
        if kind == "source" and not COMMIT.fullmatch(require_text(record, "commit")):
            raise ValueError(f"{identifier}: source evidence requires a full commit ID")
        if kind == "validation":
            require_ref(record, "validation_ref", indexes["validations"])
        path = require_text(record, "path")
        content = (retained or {}).get((identifier, path, digest))
        if content is None:
            content = artifact_bytes(root, path)
        if sha256(content).hexdigest() != digest:
            raise ValueError(f"{identifier}: evidence digest mismatch")
        if digest not in snapshots:
            evidence_size += len(content)
            if evidence_size > MAX_BUNDLE_SIZE:
                raise ValueError("review bundle evidence exceeds 32 MiB")
        snapshots[digest] = content
        normalized.append({**record, "timestamp": timestamp.isoformat().replace("+00:00", "Z")})

    assessments = []
    reviewed_findings = set()
    reviewed_candidates = set()
    fingerprints: dict[str, list[str]] = {}
    for identifier, record in reviews.items():
        record = {key: value for key, value in record.items() if key not in ("root_fingerprint", "evidence_fingerprint")}
        disposition = require_text(record, "disposition")
        require_text(record, "reason")
        candidate = require_ref(record, "candidate_ref", indexes["candidates"])
        if candidate in reviewed_candidates:
            raise ValueError(f"{identifier}: each candidate can have only one review disposition")
        reviewed_candidates.add(candidate)
        references = record.get("evidence_ids")
        if disposition not in DISPOSITIONS or not isinstance(references, list) or not references:
            raise ValueError(f"{identifier}: invalid disposition or empty evidence_ids")
        if any(not isinstance(ref, str) or ref not in evidence for ref in references):
            raise ValueError(f"{identifier}: evidence_ids contains an unknown ID")
        kinds = {evidence[ref]["kind"] for ref in references}
        if any(evidence[ref].get("request_ref") not in references for ref in references if evidence[ref]["kind"] == "response"):
            raise ValueError(f"{identifier}: include the request for each response")
        if disposition in ("expected-behavior", "scanner-false-positive", "actual-vulnerability") and "control" not in kinds:
            raise ValueError(f"{identifier}: {disposition} requires control evidence")
        if disposition == "duplicate-root-cause":
            require_ref(record, "duplicate_of", indexes["findings"])
        if disposition != "actual-vulnerability":
            if "finding_ref" in record:
                raise ValueError(f"{identifier}: only actual-vulnerability may export a finding")
            assessments.append(record)
            continue
        finding = require_ref(record, "finding_ref", indexes["findings"])
        validation = require_ref(record, "validation_ref", indexes["validations"])
        proof = indexes["validations"][validation]
        if (
            proof["status"] != "passed" or proof.get("candidate_ref") != candidate
            or proof.get("finding_ref") != finding
            or not any(evidence[ref]["kind"] == "validation" and evidence[ref]["validation_ref"] == validation for ref in references)
            or not {"source", "response"}.intersection(kinds)
            or indexes["findings"][finding]["status"] not in ("confirmed", "submitted")
            or finding in reviewed_findings
        ):
            raise ValueError(f"{identifier}: finding requires one matching passed validation and linked observations")
        reviewed_findings.add(finding)
        fingerprint_fields = [require_text(record, name) for name in ("component", "endpoint", "root_cause")]
        fingerprint_fields.append(indexes["findings"][finding]["class"])
        fingerprint = sha256(json.dumps(fingerprint_fields, separators=(",", ":")).encode()).hexdigest()
        evidence_fingerprint = sha256("".join(sorted({evidence[ref]["sha256"] for ref in references})).encode()).hexdigest()
        assessments.append({**record, "root_fingerprint": fingerprint, "evidence_fingerprint": evidence_fingerprint})
        fingerprints.setdefault(fingerprint, []).append(finding)

    confirmed = {identifier for identifier, row in indexes["findings"].items() if row["status"] in ("confirmed", "submitted")}
    if confirmed != reviewed_findings:
        raise ValueError("each confirmed or submitted finding requires an evidence review")
    duplicates = [sorted(group) for _, group in sorted(fingerprints.items()) if len(group) > 1]
    return {"schema_version": FORMAT_VERSION, "evidence": normalized, "reviews": assessments,
            "documents": documents, "possible_duplicates": duplicates}, snapshots


def validate_documents(documents: dict) -> dict[str, dict]:
    if set(documents) - set(VALIDATORS):
        raise ValueError("review bundle contains an unknown document type")
    indexes = {}
    authorization_refs = set()
    for name, (_, _, validator, _) in VALIDATORS.items():
        if name not in documents:
            indexes[name] = {}
            continue
        payload = documents[name]
        errors = validator(payload)
        if errors:
            raise ValueError(f"{name}: {'; '.join(errors)}")
        if name not in ("assets", "findings"):
            authorization_refs.add(payload["authorization_ref"])
        if name == "findings" and "findings" not in payload:
            payload = {"findings": [payload]}
        indexes[name] = index_records(payload, name)

    if len(authorization_refs) > 1:
        raise ValueError("review documents must share the same authorization_ref")

    for source, field, dest, mandatory in (
        ("assets", "parent", "assets", False),
        ("surfaces", "asset_id", "assets", True),
        ("surfaces", "parent_id", "surfaces", False),
        ("candidates", "surface_id", "surfaces", True),
        ("candidates", "validation_ref", "validations", False),
        ("leads", "validation_ref", "validations", False),
        ("validations", "candidate_ref", "candidates", True),
        ("validations", "correlation_ref", "correlations", False),
        ("validations", "finding_ref", "findings", False),
        ("correlations", "candidate_ref", "candidates", True),
        ("correlations", "lead_ref", "leads", True),
        ("correlations", "merged_candidate_ref", "candidates", False),
        ("sessions", "cleanup_ref", "cleanups", False),
        ("cleanups", "session_ref", "sessions", True),
        ("submissions", "finding_ref", "findings", True),
    ):
        for identifier, record in indexes[source].items():
            if mandatory or field in record:
                reference = require_ref(record, field, indexes[dest])
                target = indexes[dest][reference]
                if (source, field) == ("candidates", "validation_ref") and target["candidate_ref"] != identifier:
                    raise ValueError(f"{identifier}: validation must reference the same candidate")
                if source == "sessions" and (target["session_ref"] != identifier or (record["status"] == "cleaned" and target["status"] != "verified")):
                    raise ValueError(f"{identifier}: cleanup must match the session and verify a cleaned session")
                if source == "submissions" and record["status"] in ("ready", "submitted"):
                    if target["status"] not in ("confirmed", "submitted") or target["severity"] != record["severity_claim"]:
                        raise ValueError(f"{identifier}: submission requires a confirmed finding at the same severity")
    return indexes
