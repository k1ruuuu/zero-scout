from __future__ import annotations

from pathlib import Path
from typing import Any

from .schema_tools import load_yaml, summarize_by, validate_collection, validate_status_requirements
from .validate import load_yaml_file
from .taxonomy import validate_candidate_classes


def load_candidates(path: str | Path) -> Any:
    return load_yaml(path)


def schema() -> dict:
    return load_yaml_file(".agents/contracts/candidate-schema.yaml")


def validate_candidates(data: Any, candidate_schema: dict | None = None) -> list[str]:
    candidate_schema = candidate_schema or schema()
    if not isinstance(data, dict):
        return ["candidate inventory must be a mapping"]

    errors = validate_collection(
        data,
        candidate_schema,
        item_key="candidates",
        required_key="candidate_required",
    )
    errors.extend(
        validate_status_requirements(data, item_key="candidates", noun="candidate")
    )
    errors.extend(validate_candidate_classes(data))
    return errors


def summarize(data: dict) -> str:
    return summarize_by(data.get("candidates") or [], label="candidates", group_key="status")
