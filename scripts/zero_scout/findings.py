from __future__ import annotations

from pathlib import Path
from typing import Any

from .schema_tools import load_yaml, records, summarize_by, validate_collection
from .validate import load_yaml_file, read_text

SPECULATIVE_PHRASES = ("could potentially", "might allow", "in theory")
CONFIRMED_STATUSES = ("confirmed", "submitted")
DEFAULT_REPORT_STYLE = "hackerone"
REPORT_STYLES = {
    "hackerone": "templates/finding.md",
    "bugcrowd": "templates/finding-bugcrowd.md",
    "yeswehack": "templates/finding-yeswehack.md",
}


def load_findings(path: str | Path) -> Any:
    return load_yaml(path)


def schema() -> dict:
    return load_yaml_file(".agents/contracts/finding-schema.yaml")


def _wrap(data: dict) -> dict:
    if "findings" in data:
        return data
    return {"findings": [data]}


def _format_value(value: Any) -> str:
    if isinstance(value, list):
        return "\n".join(f"- {item}" for item in value) if value else "None"
    if value is None or value == "":
        return "None"
    return str(value)


def validate_findings(data: Any, finding_schema: dict | None = None) -> list[str]:
    finding_schema = finding_schema or schema()
    if not isinstance(data, dict):
        return ["finding document must be a mapping"]

    wrapped = _wrap(data)
    errors = validate_collection(
        wrapped,
        finding_schema,
        item_key="findings",
        required_key="required",
    )
    for index, finding in enumerate(records(wrapped, "findings")):
        if not isinstance(finding, dict):
            continue
        label = f"findings[{index}]"
        for field in ("summary", "impact"):
            text = str(finding.get(field) or "").lower()
            for phrase in SPECULATIVE_PHRASES:
                if phrase in text:
                    errors.append(f"{label}: '{field}' contains speculative phrase '{phrase}'")

        for key, value in finding.items():
            text = _format_value(value)
            if "{{" in text or "}}" in text:
                errors.append(f"{label}: '{key}' contains unrendered template placeholder")

        if finding.get("status") in CONFIRMED_STATUSES and finding.get("confidence") != "confirmed":
            errors.append(f"{label}: '{finding.get('status')}' finding requires confidence 'confirmed'")
    return errors


def render_finding(
    data: Any,
    template_path: str | None = None,
    *,
    style: str = DEFAULT_REPORT_STYLE,
) -> str:
    if style not in REPORT_STYLES:
        raise ValueError(f"unknown report style: {style}")
    if not isinstance(data, dict):
        raise ValueError("finding document must be a mapping")
    records = data["findings"] if "findings" in data else [data]
    if not isinstance(records, list) or len(records) != 1:
        raise ValueError("render requires a single finding")
    finding = records[0]
    errors = validate_findings(finding)
    if errors:
        raise ValueError("; ".join(errors))

    finding_schema = schema()
    fields = set(finding_schema.get("required") or []) | set(finding_schema.get("optional") or [])
    context = {field: _format_value(finding.get(field)) for field in fields}
    return read_text(REPORT_STYLES[style] if template_path is None else template_path).format_map(context)


def summarize(data: dict) -> str:
    records = data["findings"] if "findings" in data else [data]
    return summarize_by(records, label="findings", group_key="severity")
