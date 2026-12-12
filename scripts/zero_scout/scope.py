from __future__ import annotations

from datetime import datetime, timezone
import ipaddress
import re
from typing import Any

from .schema_tools import inspect_structure, parse_timestamp

LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", re.ASCII)
RELATIONSHIPS = ("redirect", "cname")
SCOPE_VERSION = 1


def hostname(value: Any) -> str:
    if not isinstance(value, str) or value != value.strip():
        raise ValueError("hostname must be a DNS name")
    if value.endswith("."):
        value = value[:-1]
    if not value.isascii():
        raise ValueError("hostname must be ASCII; use a verified IDNA A-label")
    value = value.lower()
    labels = value.split(".")
    if len(value) > 253 or len(labels) < 2 or not all(LABEL.fullmatch(label) for label in labels):
        raise ValueError("invalid DNS hostname")
    try:
        ipaddress.ip_address(value)
    except ValueError:
        if not labels[-1].isdigit():
            return value
    raise ValueError("IP literals and numeric TLDs are unsupported")


def parse_patterns(values: Any, *, required: bool) -> tuple[tuple[str, bool], ...]:
    if not isinstance(values, list) or (required and not values):
        raise ValueError("scope patterns must be a list (include must be nonempty)")
    result = []
    for value in values:
        wildcard = isinstance(value, str) and value.startswith("*.")
        result.append((hostname(value[2:] if wildcard else value), wildcard))
    return tuple(result)


def required_text(data: dict, field: str) -> str:
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"'{field}' must be a nonempty string")
    return value


def evaluate_scope(policy: Any, *, at: datetime | None = None) -> dict[str, str]:
    if not isinstance(policy, dict) or type(policy.get("schema_version")) is not int or policy["schema_version"] != SCOPE_VERSION:
        raise ValueError(f"scope policy requires schema_version {SCOPE_VERSION}")
    errors = inspect_structure(policy)
    if errors:
        raise ValueError("; ".join(errors))
    reference = required_text(policy, "authorization_ref")
    expires = parse_timestamp(policy.get("expires_at"))
    now = parse_timestamp(at) if at is not None else datetime.now(timezone.utc)
    if expires is None or now is None:
        raise ValueError("scope expiry and evaluation time require a timezone")
    include = parse_patterns(policy.get("include"), required=True)
    exclude = parse_patterns(policy.get("exclude", []), required=False)
    assets = policy.get("assets")
    if not isinstance(assets, list):
        raise ValueError("scope assets must be a list")

    entries: dict[str, dict] = {}
    for entry in assets:
        if not isinstance(entry, dict):
            raise ValueError("scope asset must be a mapping")
        host = hostname(entry.get("host"))
        if host in entries:
            raise ValueError(f"duplicate scope asset '{host}'")
        if entry.get("ownership") not in ("confirmed", "unknown", "third-party"):
            raise ValueError(f"{host}: invalid ownership status")
        if entry.get("ownership") == "confirmed":
            required_text(entry, "ownership_ref")
        if "expires_at" in entry and parse_timestamp(entry["expires_at"]) is None:
            raise ValueError(f"{host}: invalid asset expiry")
        entries[host] = entry

    decisions: dict[str, str] = {}
    for host, entry in entries.items():
        asset_expires = parse_timestamp(entry.get("expires_at", expires))
        if now >= min(expires, asset_expires):
            decisions[host] = "expired"
        elif any(host.endswith(f".{base}") or (host == base and not wildcard) for base, wildcard in exclude):
            decisions[host] = "excluded"
        elif not any(host.endswith(f".{base}") if wildcard else host == base for base, wildcard in include):
            decisions[host] = "not-included"
        elif entry.get("authorization_ref") != reference or entry["ownership"] != "confirmed":
            decisions[host] = "unverified"
        else:
            decisions[host] = "recorded-in-scope"

    links = policy.get("observed_links", [])
    if not isinstance(links, list):
        raise ValueError("observed_links must be a list")
    outgoing: dict[str, set[str]] = {}
    for link in links:
        if not isinstance(link, dict) or link.get("kind") not in RELATIONSHIPS:
            raise ValueError("scope links must be observed redirects or CNAMEs")
        source = hostname(link.get("source"))
        destination = hostname(link.get("destination"))
        required_text(link, "evidence_ref")
        if source not in entries:
            raise ValueError(f"scope link source '{source}' is not inventoried")
        outgoing.setdefault(source, set()).add(destination)

    # Work back from verified leaves. An unknown destination or a cycle
    # cannot be cleared, and that uncertainty propagates to its ancestors.
    incoming: dict[str, set[str]] = {}
    eligible = {host for host in decisions if decisions[host] == "recorded-in-scope"}
    remaining = {host: len(outgoing.get(host, ())) for host in eligible}
    pending = [host for host in eligible if not remaining[host]]
    for host in eligible:
        for destination in outgoing.get(host, ()):
            incoming.setdefault(destination, set()).add(host)
    cleared = set()
    while pending:
        host = pending.pop()
        cleared.add(host)
        for parent in incoming.get(host, ()):
            remaining[parent] -= 1
            if remaining[parent] == 0:
                pending.append(parent)
    for host in eligible - cleared:
        decisions[host] = "unverified-destination"
    return dict(sorted(decisions.items()))
