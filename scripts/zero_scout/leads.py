from __future__ import annotations

from pathlib import Path
from typing import Any

from .schema_tools import load_yaml, summarize_by, validate_collection, validate_status_requirements
from .validate import load_yaml_file


def load_leads(path: str | Path) -> Any:
    return load_yaml(path)


def schema() -> dict:
    return load_yaml_file(".agents/contracts/source-lead-schema.yaml")


def validate_leads(data: Any, lead_schema: dict | None = None) -> list[str]:
    lead_schema = lead_schema or schema()
    if not isinstance(data, dict):
        return ["source lead inventory must be a mapping"]

    errors = validate_collection(
        data,
        lead_schema,
        item_key="leads",
        required_key="lead_required",
    )
    errors.extend(validate_status_requirements(data, item_key="leads", noun="lead"))
    return errors


def summarize(data: dict) -> str:
    return summarize_by(data.get("leads") or [], label="leads", group_key="reachability")
