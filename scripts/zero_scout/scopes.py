from __future__ import annotations

import fnmatch
import ipaddress
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from .schema_tools import load_yaml, summarize_by, validate_collection
from .validate import load_yaml_file

PASSIVE_ONLY = ["passive"]
ACTIVE_TECHNIQUES = {
    "active_read_only",
    "controlled_state_change",
    "high_impact_validation",
}


def load_scope_snapshot(path: str | Path) -> Any:
    return load_yaml(path)


def schema() -> dict:
    return load_yaml_file(".agents/contracts/scope-schema.yaml")


def _parse_time(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def _target_host(value: str) -> str:
    candidate = value.strip()
    if "://" in candidate:
        return (urlsplit(candidate).hostname or "").lower().rstrip(".")
    return candidate.split("/", 1)[0].split(":", 1)[0].lower().rstrip(".")


def _matches(pattern: str, target: str, asset_type: str, target_type: str) -> bool:
    pattern = pattern.strip()
    target = target.strip()
    if not pattern or not target:
        return False

    if asset_type == "wildcard":
        return fnmatch.fnmatchcase(target.casefold(), pattern.casefold())

    if asset_type in {"domain", "subdomain", "hostname"} and target_type in {"domain", "subdomain", "hostname", "service", "url", "api"}:
        host = _target_host(target)
        rule = pattern.lower().rstrip(".")
        if rule.startswith("*."):
            suffix = rule[2:]
            return host != suffix and host.endswith("." + suffix)
        return host == rule

    if asset_type == "ip" and target_type == "ip":
        try:
            address = ipaddress.ip_address(target)
            if "/" in pattern:
                return address in ipaddress.ip_network(pattern, strict=False)
            return address == ipaddress.ip_address(pattern)
        except ValueError:
            return False

    if asset_type in {"url", "api"} and target_type in {"url", "api"}:
        parts = urlsplit(target if "://" in target else "//" + target)
        normalized = f"{parts.scheme.lower()}://{(parts.hostname or '').lower()}{parts.path or '/'}"
        return fnmatch.fnmatchcase(normalized, pattern.rstrip("/"))

    return fnmatch.fnmatchcase(target.casefold(), pattern.casefold())


def validate_scope_snapshot(data: Any, scope_schema: dict | None = None) -> list[str]:
    scope_schema = scope_schema or schema()
    if not isinstance(data, dict):
        return ["scope snapshot must be a mapping"]

    errors = validate_collection(
        data,
        scope_schema,
        item_key="entries",
        required_key="entry_required",
    )
    entries = data.get("entries")
    if not isinstance(entries, list):
        return errors

    by_id: dict[str, dict[str, Any]] = {}
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            continue
        entry_id = entry.get("id")
        if isinstance(entry_id, str):
            by_id[entry_id] = entry
        if entry.get("disposition") == "include" and not entry.get("authorization_ref"):
            errors.append(f"entries[{index}]: include requires authorization_ref")
        if entry.get("allowed_techniques") is not None and not isinstance(entry["allowed_techniques"], list):
            errors.append(f"entries[{index}]: allowed_techniques must be a list")
        if entry.get("forbidden_techniques") is not None and not isinstance(entry["forbidden_techniques"], list):
            errors.append(f"entries[{index}]: forbidden_techniques must be a list")

    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            continue
        parent_id = entry.get("parent_id")
        if parent_id and parent_id not in by_id:
            errors.append(f"entries[{index}]: unresolved parent_id '{parent_id}'")
        visited: set[str] = set()
        current = entry
        while current.get("parent_id"):
            parent_id = current["parent_id"]
            if parent_id in visited:
                errors.append(f"entries[{index}]: parent cycle includes '{parent_id}'")
                break
            visited.add(parent_id)
            current = by_id.get(parent_id, {})
            if not current:
                break

    if _parse_time(data.get("fetched_at")) is None:
        errors.append("fetched_at must be an ISO-8601 timestamp with timezone")
    if _parse_time(data.get("expires_at")) is None:
        errors.append("expires_at must be an ISO-8601 timestamp with timezone")
    return errors


def evaluate_scope(
    snapshot: dict[str, Any],
    target: str,
    *,
    target_type: str,
    technique: str = "passive",
    now: datetime | None = None,
) -> dict[str, Any]:
    """Fail-closed scope decision. Exclusions always override inclusions."""
    now = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    snapshot_expiry = _parse_time(snapshot.get("expires_at"))
    if snapshot_expiry is None or snapshot_expiry <= now:
        return {
            "target": target,
            "target_type": target_type,
            "scope_status": "uncertain",
            "technique_authorized": False,
            "authorization_ref": None,
            "matched_entry_id": None,
            "reason": "scope_snapshot_expired_or_invalid",
        }

    entries = snapshot.get("entries") or []
    by_id = {entry.get("id"): entry for entry in entries if isinstance(entry, dict)}
    matches = [
        entry for entry in entries
        if isinstance(entry, dict)
        and _matches(str(entry.get("pattern", "")), target, str(entry.get("asset_type", "")), target_type)
    ]

    if not matches:
        return {
            "scope_status": "uncertain",
            "technique_authorized": False,
            "authorization_ref": None,
            "matched_entry_id": None,
            "reason": "no_matching_scope_entry",
        }

    def inherited_exclusion(entry: dict[str, Any]) -> dict[str, Any] | None:
        current = entry
        visited: set[str] = set()
        while current:
            if current.get("disposition") == "exclude":
                return current
            parent_id = current.get("parent_id")
            if not parent_id or parent_id in visited:
                return None
            visited.add(parent_id)
            current = by_id.get(parent_id, {})
        return None

    exclusions = [entry for entry in matches if inherited_exclusion(entry)]
    if exclusions:
        excluded = max(exclusions, key=lambda item: len(str(item.get("pattern", ""))))
        root_exclusion = inherited_exclusion(excluded) or excluded
        return {
            "scope_status": "out-of-scope",
            "technique_authorized": False,
            "authorization_ref": None,
            "matched_entry_id": root_exclusion.get("id"),
            "reason": "explicit_or_inherited_exclusion",
        }

    inclusions = [entry for entry in matches if entry.get("disposition") == "include"]
    if not inclusions:
        return {
            "scope_status": "uncertain",
            "technique_authorized": False,
            "authorization_ref": None,
            "matched_entry_id": None,
            "reason": "no_inclusion_entry",
        }

    selected = max(inclusions, key=lambda item: len(str(item.get("pattern", ""))))
    entry_expiry = _parse_time(selected.get("expires_at")) if selected.get("expires_at") else snapshot_expiry
    if entry_expiry is None or entry_expiry <= now:
        return {
            "scope_status": "uncertain",
            "technique_authorized": False,
            "authorization_ref": selected.get("authorization_ref"),
            "matched_entry_id": selected.get("id"),
            "reason": "scope_entry_expired_or_invalid",
        }

    authorization_ref = selected.get("authorization_ref")
    if not authorization_ref:
        return {
            "scope_status": "uncertain",
            "technique_authorized": False,
            "authorization_ref": None,
            "matched_entry_id": selected.get("id"),
            "reason": "missing_authorization_reference",
        }

    allowed = selected.get("allowed_techniques") or PASSIVE_ONLY
    forbidden = selected.get("forbidden_techniques") or []
    if not isinstance(allowed, list) or not isinstance(forbidden, list):
        return {
            "scope_status": "uncertain",
            "technique_authorized": False,
            "authorization_ref": authorization_ref,
            "matched_entry_id": selected.get("id"),
            "reason": "invalid_technique_allowlist",
        }
    technique_allowed = technique in allowed and technique not in forbidden
    return {
        "scope_status": "in-scope",
        "technique_authorized": technique_allowed,
        "authorization_ref": authorization_ref,
        "matched_entry_id": selected.get("id"),
        "allowed_techniques": allowed,
        "reason": "scope_match" if technique_allowed else "technique_not_explicitly_allowed",
    }


def summarize_scope(data: dict[str, Any]) -> str:
    return summarize_by(data.get("entries") or [], label="scope_entries", group_key="disposition")


def evaluate_redirect_chain(
    snapshot: dict[str, Any],
    destinations: list[str],
    *,
    technique: str = "active_read_only",
    now: datetime | None = None,
) -> dict[str, Any]:
    """Re-check every redirect destination and stop at the first unapproved hop."""
    decisions: list[dict[str, Any]] = []
    for index, destination in enumerate(destinations):
        decision = evaluate_scope(
            snapshot,
            destination,
            target_type="url",
            technique=technique,
            now=now,
        )
        decisions.append({"index": index, "target": destination, **decision})
        if decision["scope_status"] != "in-scope" or not decision["technique_authorized"]:
            return {
                "allowed": False,
                "checked": decisions,
                "blocked_at": index,
                "reason": decision["reason"],
            }
    return {"allowed": True, "checked": decisions, "blocked_at": None, "reason": "all_redirects_authorized"}
