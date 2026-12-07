from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from .schema_tools import FORBIDDEN_KEYS, load_yaml, summarize_by, validate_collection
from .validate import load_yaml_file

CLEANED = "cleaned"
SESSION_FORBIDDEN_KEYS = FORBIDDEN_KEYS | {
    "backdoor",
    "webshell",
    "web_shell",
    "implant",
    "payload",
    "keylogger",
    "rootkit",
}


def load_sessions(path: str | Path) -> Any:
    return load_yaml(path)


def schema() -> dict:
    return load_yaml_file(".agents/contracts/access-session-schema.yaml")


def parse_timestamp(value: Any) -> datetime | None:
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (ValueError, TypeError):
        return None


def validate_sessions(data: Any, session_schema: dict | None = None) -> list[str]:
    session_schema = session_schema or schema()
    if not isinstance(data, dict):
        return ["session inventory must be a mapping"]

    errors = validate_collection(
        data,
        session_schema,
        item_key="sessions",
        required_key="session_required",
        forbidden_keys=SESSION_FORBIDDEN_KEYS,
    )
    for index, session in enumerate(data.get("sessions") or []):
        if not isinstance(session, dict):
            continue
        label = f"sessions[{index}]"
        if session.get("status") == CLEANED and not session.get("cleanup_ref"):
            errors.append(f"{label}: cleaned session requires a cleanup_ref")

        started = parse_timestamp(session.get("started_at"))
        expires = parse_timestamp(session.get("expires_at"))
        if started and expires and expires < started:
            errors.append(f"{label}: expires_at must not be earlier than started_at")
    return errors


def summarize(data: dict) -> str:
    return summarize_by(data.get("sessions") or [], label="sessions", group_key="status")
