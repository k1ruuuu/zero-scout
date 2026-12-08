from __future__ import annotations

from typing import Any

from .validate import frontmatter, load_yaml_file, read_text
from .manifest import GROUPS, ROOT, registry_entries

CONTRACT_PATH = ".agents/contracts/version-contract.yaml"


def audit_versions() -> tuple[list[str], list[tuple[str, str, str]]]:
    contract = load_yaml_file(CONTRACT_PATH)
    data = load_manifest()
    errors: list[str] = []
    rows: list[tuple[str, str, str]] = []

    if data.get("schema_version") != contract["schema_version"]:
        errors.append(f"manifest: schema_version must be {contract['schema_version']}")
    rows.append(("manifest", "schema_version", str(data.get("schema_version"))))

    for group in GROUPS:
        allowed = contract["policy"].get(f"{group}_versions", contract["policy"]["canonical_versions"])
        for _, item in registry_entries(data, (group,)):
            identifier = item.get("id")
            path = item.get("path")
            if not path or not (ROOT / path).is_file():
                continue
            if group == "adapters" and not path.endswith((".md", ".yaml")):
                continue
            metadata = frontmatter(path) if path.endswith((".md",)) else load_yaml_file(path)
            version = metadata.get("version") if isinstance(metadata, dict) else None
            rows.append((identifier, group, str(version)))
            if version is None and group == "adapters":
                continue
            if version is None and group == "references":
                schema = metadata.get("schema_version") if isinstance(metadata, dict) else None
                if schema == contract["schema_version"]:
                    rows[-1] = (identifier, group, f"schema_version {schema}")
                continue
            if version not in allowed:
                errors.append(f"{identifier}: version {version!r} is not supported for {group}")

    for item in data.get("contracts") or []:
        payload = load_yaml_file(item["path"])
        version = payload.get("version")
        rows.append((item["id"], "contracts", str(version)))
        if version not in contract["policy"]["contract_versions"]:
            errors.append(f"{item['id']}: unsupported contract version {version!r}")

    return errors, rows


def load_manifest():
    from .manifest import load_manifest as loader

    return loader()
