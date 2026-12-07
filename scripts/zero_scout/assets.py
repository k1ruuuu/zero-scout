"""P02 asset inventory validator. Phase-specific rules stay in this module."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .schema_tools import load_yaml, summarize_by, validate_collection
from .validate import load_yaml_file

ACTIVE_SCOPES = {"in-scope"}
VALID_OWNERSHIP = {"confirmed", "probable"}


def load_inventory(path: str | Path) -> Any:
    return load_yaml(path)


def schema() -> dict:
    return load_yaml_file(".agents/contracts/asset-schema.yaml")


def validate_inventory(data: Any, asset_schema: dict | None = None) -> list[str]:
    asset_schema = asset_schema or schema()
    if not isinstance(data, dict):
        return ["inventory must be a mapping"]

    errors = validate_collection(
        data,
        asset_schema,
        item_key="assets",
        required_key="asset_required",
    )
    for index, asset in enumerate(data.get("assets") or []):
        if not isinstance(asset, dict):
            continue
        if asset.get("scope_status") in ACTIVE_SCOPES:
            if asset.get("owner_confidence") not in VALID_OWNERSHIP:
                errors.append(f"assets[{index}]: in-scope requires confirmed or probable ownership")
    return errors


def summarize(data: dict) -> str:
    return summarize_by(data.get("assets") or [], label="assets", group_key="scope_status")
