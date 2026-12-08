from __future__ import annotations

from pathlib import Path
from typing import Any

from .schema_tools import FORBIDDEN_KEYS, load_yaml, records, summarize_by, validate_collection
from .validate import load_yaml_file

VERIFIED = "verified"
FAILED = "failed"
CLEANUP_FORBIDDEN_KEYS = FORBIDDEN_KEYS | {
    "delete_logs",
    "log_delete",
    "wipe",
    "timestamp_edit",
    "evidence_delete",
    "cover_tracks",
}


def load_cleanups(path: str | Path) -> Any:
    return load_yaml(path)


def schema() -> dict:
    return load_yaml_file(".agents/contracts/cleanup-schema.yaml")


def validate_cleanups(data: Any, cleanup_schema: dict | None = None) -> list[str]:
    cleanup_schema = cleanup_schema or schema()
    if not isinstance(data, dict):
        return ["cleanup record inventory must be a mapping"]

    errors = validate_collection(
        data,
        cleanup_schema,
        item_key="cleanups",
        required_key="cleanup_required",
        forbidden_keys=CLEANUP_FORBIDDEN_KEYS,
    )
    for index, record in enumerate(records(data, "cleanups")):
        if not isinstance(record, dict):
            continue
        label = f"cleanups[{index}]"
        status = record.get("status")
        if status == VERIFIED:
            if not record.get("completed_at"):
                errors.append(f"{label}: verified cleanup requires completed_at")
            if not record.get("verification_ref"):
                errors.append(f"{label}: verified cleanup requires a verification_ref")
        elif status == FAILED and not record.get("notes"):
            errors.append(f"{label}: failed cleanup requires a reason in notes")
    return errors


def summarize(data: dict) -> str:
    return summarize_by(data.get("cleanups") or [], label="cleanups", group_key="status")
