from __future__ import annotations

from pathlib import Path
from typing import Any

from .schema_tools import load_yaml, summarize_by, validate_collection, validate_status_requirements
from .validate import load_yaml_file

KILLED = "killed"


def load_correlations(path: str | Path) -> Any:
    return load_yaml(path)


def schema() -> dict:
    return load_yaml_file(".agents/contracts/correlation-schema.yaml")


def validate_correlations(data: Any, correlation_schema: dict | None = None) -> list[str]:
    correlation_schema = correlation_schema or schema()
    if not isinstance(data, dict):
        return ["correlation inventory must be a mapping"]

    errors = validate_collection(
        data,
        correlation_schema,
        item_key="correlations",
        required_key="correlation_required",
    )
    errors.extend(
        validate_status_requirements(data, item_key="correlations", noun="correlation", killed=KILLED, promoted="__never__")
    )
    return errors


def summarize(data: dict) -> str:
    return summarize_by(data.get("correlations") or [], label="correlations", group_key="disposition")
