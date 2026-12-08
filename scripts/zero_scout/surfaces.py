from __future__ import annotations

from pathlib import Path
from typing import Any

from .schema_tools import load_yaml, records, summarize_by, validate_collection
from .validate import load_yaml_file

ACTIVE_SOURCE = "active-authorized"


def load_surface_map(path: str | Path) -> Any:
    return load_yaml(path)


def schema() -> dict:
    return load_yaml_file(".agents/contracts/surface-schema.yaml")


def validate_surface_map(data: Any, surface_schema: dict | None = None) -> list[str]:
    surface_schema = surface_schema or schema()
    if not isinstance(data, dict):
        return ["surface map must be a mapping"]

    errors = validate_collection(
        data,
        surface_schema,
        item_key="surfaces",
        required_key="surface_required",
    )
    for index, surface in enumerate(records(data, "surfaces")):
        if not isinstance(surface, dict):
            continue
        if "auth_required" in surface and not isinstance(surface["auth_required"], bool):
            errors.append(f"surfaces[{index}]: auth_required must be a boolean")
        if surface.get("source") == ACTIVE_SOURCE and not data.get("authorization_ref"):
            errors.append(f"surfaces[{index}]: active-authorized source requires authorization_ref")
    return errors


def summarize(data: dict) -> str:
    return summarize_by(data.get("surfaces") or [], label="surfaces", group_key="type")
