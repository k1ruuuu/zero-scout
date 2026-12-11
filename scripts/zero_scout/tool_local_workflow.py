"""Explicitly authorized local evidence review; no external tool or host invocation."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import platform
import re

from .local_input import MAX_INPUT_BYTES, StrictLoader
from .schema_tools import parse_timestamp
from .tool_assurance import review_sbom
from .tool_review import review_records
from .tool_verify import verify_release_declarations
from .tool_resources import verify_resources
from .review import artifact_bytes

import yaml

DIGEST = re.compile(r"[a-f0-9]{64}")
ID = re.compile(r"[a-z0-9][a-z0-9-]{0,79}")
KINDS = {"software-review", "release-declaration", "local-sbom", "resource-manifest", "connector-review"}


def _text(value):
    return (isinstance(value, str) and 0 < len(value) <= 256 and value == value.strip()
            and not any(ord(c) < 32 or ord(c) == 127 for c in value))


def _load_yaml(raw):
    if len(raw) > MAX_INPUT_BYTES:
        raise ValueError("review input exceeds 2 MiB")
    return yaml.load(raw.decode("utf-8"), Loader=StrictLoader)


def platform_review(data, *, os_name=None, architecture=None):
    """Compare owner declarations to the current host, not actual binary compatibility."""
    checked = verify_release_declarations(data)
    if checked["error_count"]:
        raise ValueError("invalid release declarations")
    host_os = (platform.system() if os_name is None else os_name).casefold()
    host_arch = (platform.machine() if architecture is None else architecture).casefold()
    aliases = {"amd64": "x86_64", "arm64": "aarch64"}
    host_arch = aliases.get(host_arch, host_arch)
    rows = []
    for row in data["records"]:
        os_value = row["platform"].casefold()
        arch = row["architecture"].casefold()
        arch = aliases.get(arch, arch)
        known_os = {"linux", "darwin", "windows", "freebsd"}
        known_arch = {"x86_64", "aarch64", "i386", "i686", "armv7l", "riscv64"}
        state = ("unknown" if host_os not in known_os or os_value not in known_os
                 or host_arch not in known_arch or arch not in known_arch else
                 "declared-host-match" if (os_value, arch) == (host_os, host_arch)
                 else "declared-host-mismatch")
        rows.append({"id": row["id"], "state": state})
    return {"host_os": host_os, "host_architecture": host_arch, "records": rows,
            "binary_compatibility_verified": False, "publisher_authenticated": False,
            "authorization_granted": False}


def connector_review(data):
    """Inspect a sanitized operator declaration, not a real MCP config or connection."""
    fields = {"schema_version", "product", "edition", "release", "extension_release",
              "reviewed_at", "transport", "local_binding_reviewed", "permission_reviewed",
              "data_handling_reviewed", "evidence_ref"}
    if (not isinstance(data, dict) or set(data) != fields or
            type(data.get("schema_version")) is not int or data["schema_version"] != 1 or
            data["product"] != "burp-suite"):
        raise ValueError("invalid sanitized connector review")
    for field in ("release", "extension_release", "evidence_ref"):
        if not _text(data[field]):
            raise ValueError("invalid connector release/evidence reference")
    if data["edition"] not in ("community", "professional", "unknown"):
        raise ValueError("invalid edition")
    if data["transport"] not in ("local", "remote", "unknown"):
        raise ValueError("invalid declared transport")
    if parse_timestamp(data["reviewed_at"]) is None:
        raise ValueError("invalid connector review timestamp")
    fields = ("local_binding_reviewed", "permission_reviewed", "data_handling_reviewed")
    if any(type(data[key]) is not bool for key in fields):
        raise ValueError("connector review flags must be booleans")
    return {"product": "burp-suite", "edition": data["edition"],
            "documented_review_count": sum(data[key] for key in fields),
            "declared_transport": data["transport"],
            "status": "operator-declaration-only",
            "connection_verified": False, "permission_enforced": False,
            "authorization_granted": False}


def _path(root, name):
    if not _text(name) or ":" in name or "\\" in name:
        raise ValueError("invalid local path")
    relative = Path(name)
    if relative.is_absolute() or not relative.parts or ".." in relative.parts:
        raise ValueError("invalid local relative path")
    candidate = root
    for part in relative.parts:
        candidate = candidate / part
        if candidate.is_symlink():
            raise ValueError("symlink input not permitted")
    path = candidate.resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError("input outside local review root or not regular file")
    return path


def run_local_review(data, root: Path, *, approved_digest: str):
    """Run fixed internal readers on a digest-bound manifest with explicit consent.

    Approval is local operator intent, not authentication or target authorization.
    Input directories must be trusted against concurrent filesystem modifications.
    """
    if (not isinstance(data, dict) or set(data) != {"schema_version", "purpose", "inputs"} or
            type(data.get("schema_version")) is not int or data["schema_version"] != 1 or
            data["purpose"] != "offline-software-assurance"):
        raise ValueError("invalid offline review manifest")
    if not isinstance(approved_digest, str) or not DIGEST.fullmatch(approved_digest):
        raise ValueError("explicit approved manifest digest required")
    # Only scalars and fixed envelope below; reject arbitrary structures before use.
    items = data["inputs"]
    if not isinstance(items, list) or not 1 <= len(items) <= 32:
        raise ValueError("expected 1 to 32 local inputs")
    seen, paths = set(), set()
    root = root.resolve(strict=True)
    staged = []
    total = 0
    for row in items:
        if not isinstance(row, dict) or set(row) != {"id", "kind", "path", "sha256"}:
            raise ValueError("unexpected local input fields")
        if not all(_text(v) for v in row.values()) or not ID.fullmatch(row["id"]) or row["id"] in seen:
            raise ValueError("invalid or duplicate input identity")
        if row["kind"] not in KINDS or not DIGEST.fullmatch(row["sha256"]):
            raise ValueError("unsupported input kind or digest")
        seen.add(row["id"])
    digest = manifest_digest(data)
    if digest != approved_digest:
        raise ValueError("review manifest does not match approved digest")
    for row in items:
        path = _path(root, row["path"])
        if path in paths:
            raise ValueError("duplicate local input path")
        paths.add(path)
        raw = artifact_bytes(root, row["path"])
        if sha256(raw).hexdigest() != row["sha256"]:
            raise ValueError("input digest mismatch")
        total += len(raw)
        if total > 32 * 1024 * 1024:
            raise ValueError("local input total exceeds 32 MiB")
        staged.append((row, path, raw))
    results = []
    for row, path, raw in staged:
        kind = row["kind"]
        if kind == "local-sbom":
            report = review_sbom(path)
            if report["source_sha256"] != row["sha256"]:
                raise ValueError("SBOM changed during review")
        else:
            document = _load_yaml(raw)
            if kind == "software-review":
                report = review_records(document)
            elif kind == "release-declaration":
                report = platform_review(document)
            elif kind == "connector-review":
                report = connector_review(document)
            else:
                report = verify_resources(document, path.parent)
        results.append({"id": row["id"], "kind": kind, "source_sha256": row["sha256"],
                        "summary": report})
    return {"status": "local-review-completed", "manifest_sha256": digest,
            "results": results, "external_tools_invoked": False,
            "targets_contacted": False, "authorization_granted": False}


def manifest_digest(data):
    try:
        encoded = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")
    except (TypeError, ValueError) as exc:
        raise ValueError("manifest is not canonical JSON data") from exc
    return sha256(encoded).hexdigest()
