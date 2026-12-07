from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any

from .schema_tools import load_yaml, validate_collection
from .validate import load_yaml_file

SHA256_PATTERN = re.compile(r"^[a-fA-F0-9]{64}$")


def load_evidence_bundle(path: str | Path) -> Any:
    return load_yaml(path)


def schema() -> dict:
    return load_yaml_file(".agents/contracts/evidence-schema.yaml")


def normalize_timestamp(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("timestamp must be a non-empty ISO-8601 string")
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("timestamp must be valid ISO-8601") from exc
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def hash_artifact(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_relative_path(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    path = Path(value)
    normalized = value.replace("\\\\", "/")
    windows_absolute = bool(re.match(r"^[A-Za-z]:", value)) or value.startswith("\\\\")
    return not windows_absolute and not path.is_absolute() and ".." not in PurePosixPath(normalized).parts


def validate_evidence_bundle(
    data: Any,
    evidence_schema: dict | None = None,
    *,
    known_refs: set[str] | None = None,
    bundle_root: str | Path | None = None,
) -> list[str]:
    evidence_schema = evidence_schema or schema()
    if not isinstance(data, dict):
        return ["evidence bundle must be a mapping"]

    errors = validate_collection(
        data,
        evidence_schema,
        item_key="evidence",
        required_key="evidence_required",
    )
    try:
        normalize_timestamp(data.get("generated_at"))
    except ValueError as exc:
        errors.append(f"generated_at: {exc}")

    records = data.get("evidence")
    if not isinstance(records, list):
        return errors

    by_id = {
        item.get("id"): item
        for item in records
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }
    external_refs = known_refs or set()

    for index, record in enumerate(records):
        if not isinstance(record, dict):
            continue
        label = f"evidence[{index}]"
        if not isinstance(record.get("id"), str) or not record["id"].strip():
            errors.append(f"{label}: id must be a non-empty string")

        try:
            normalize_timestamp(record.get("captured_at"))
        except ValueError as exc:
            errors.append(f"{label}: {exc}")

        digest = record.get("sha256")
        if not isinstance(digest, str) or not SHA256_PATTERN.fullmatch(digest):
            errors.append(f"{label}: sha256 must contain exactly 64 hexadecimal characters")

        artifact_path = record.get("artifact_path")
        if artifact_path is not None and not _safe_relative_path(artifact_path):
            errors.append(f"{label}: artifact_path must be a safe relative path")

        if record.get("kind") == "source_excerpt":
            for field in ("commit", "path", "line"):
                if record.get(field) in (None, ""):
                    errors.append(f"{label}: source_excerpt requires {field}")
            if record.get("path") and not _safe_relative_path(record["path"]):
                errors.append(f"{label}: source path must be a safe repository-relative path")
            if record.get("line") is not None and (not isinstance(record["line"], int) or record["line"] < 1):
                errors.append(f"{label}: source line must be a positive integer")

        if bundle_root is not None and artifact_path and _safe_relative_path(artifact_path):
            root = Path(bundle_root).resolve()
            artifact = (root / artifact_path).resolve()
            if not artifact.is_relative_to(root):
                errors.append(f"{label}: artifact_path resolves outside the evidence bundle")
            elif not artifact.is_file():
                errors.append(f"{label}: artifact file does not exist")
            elif isinstance(digest, str) and SHA256_PATTERN.fullmatch(digest):
                if hash_artifact(artifact) != digest.lower():
                    errors.append(f"{label}: sha256 does not match artifact bytes")

        if record.get("kind") == "source_excerpt" and record.get("commit"):
            commit = str(record["commit"])
            if not re.fullmatch(r"[a-fA-F0-9]{7,64}", commit):
                errors.append(f"{label}: commit must be a hexadecimal commit identifier")

        for field, expected_kind in (("request_ref", "http_request"), ("response_ref", "http_response")):
            reference = record.get(field)
            if not reference:
                continue
            if not isinstance(reference, str):
                errors.append(f"{label}: {field} must be a string evidence ID")
                continue
            target = by_id.get(reference)
            if target is None:
                errors.append(f"{label}: unresolved {field} '{reference}'")
            elif target.get("kind") != expected_kind:
                errors.append(f"{label}: {field} '{reference}' must reference {expected_kind}")

        related = record.get("related_refs") or []
        if not isinstance(related, list):
            errors.append(f"{label}: related_refs must be a list")
        else:
            for reference in related:
                if not isinstance(reference, str):
                    errors.append(f"{label}: related_refs entries must be strings")
                elif reference not in by_id and reference not in external_refs:
                    errors.append(f"{label}: unresolved related reference '{reference}'")

    return errors


def evidence_ids(data: dict[str, Any]) -> set[str]:
    return {
        item["id"]
        for item in data.get("evidence") or []
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }
