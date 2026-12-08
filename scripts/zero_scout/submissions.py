from __future__ import annotations

from pathlib import Path
from typing import Any

from .schema_tools import load_yaml, records, summarize_by, validate_collection
from .validate import load_yaml_file

READY_STATUSES = ("ready", "submitted")
SUBMITTED = "submitted"
REJECTED = "rejected"


def load_submissions(path: str | Path) -> Any:
    return load_yaml(path)


def schema() -> dict:
    return load_yaml_file(".agents/contracts/submission-schema.yaml")


def validate_submissions(data: Any, submission_schema: dict | None = None) -> list[str]:
    submission_schema = submission_schema or schema()
    if not isinstance(data, dict):
        return ["submission inventory must be a mapping"]

    errors = validate_collection(
        data,
        submission_schema,
        item_key="submissions",
        required_key="submission_required",
    )
    for index, record in enumerate(records(data, "submissions")):
        if not isinstance(record, dict):
            continue
        label = f"submissions[{index}]"
        status = record.get("status")
        if status in READY_STATUSES and not record.get("severity_argument_ref"):
            errors.append(f"{label}: {status} submission requires a severity_argument_ref")
        if status == SUBMITTED and not record.get("submitted_ref"):
            errors.append(f"{label}: submitted requires a submitted_ref")
        if status == REJECTED and not record.get("notes"):
            errors.append(f"{label}: rejected submission requires a reason in notes")
    return errors


def summarize(data: dict) -> str:
    return summarize_by(data.get("submissions") or [], label="submissions", group_key="status")
