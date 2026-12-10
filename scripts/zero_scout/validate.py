from __future__ import annotations

import json
import os
import re
import tomllib
from pathlib import Path

import yaml

from .manifest import GROUPS, ROOT, load_manifest, registry_entries
from .local_input import read_local_yaml
from .phase_metadata import audit_metadata
from .tool_inventory import load_catalog, validate_catalog

FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)
GENERATED_FILES = {
    "package.json",
    "package-lock.json",
    "bun.lock",
    "pnpm-lock.yaml",
    "yarn.lock",
    ".gitignore",
}


def read_text(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8")


def load_yaml_file(relative_path: str) -> dict:
    return yaml.safe_load(read_text(relative_path)) or {}


def frontmatter(relative_path: str) -> dict | None:
    match = FRONTMATTER.match(read_text(relative_path))
    if not match:
        return None
    return yaml.safe_load(match.group(1)) or {}


def adapter_files() -> list[str]:
    data = load_manifest()
    files = {item["path"] for _, item in registry_entries(data, ("adapters",)) if item.get("path")}
    for directory in (".claude", ".opencode", ".codex", ".gemini"):
        base = ROOT / directory
        if not base.exists():
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [name for name in dirnames if name != "node_modules"]
            for filename in filenames:
                if filename in GENERATED_FILES:
                    continue
                path = Path(dirpath) / filename
                files.add(str(path.relative_to(ROOT)))
    files.add("AGENTS.md")
    return sorted(files)


def validate() -> list[str]:
    errors: list[str] = []
    data = load_manifest()
    try:
        errors.extend(validate_catalog(load_catalog()))
    except (OSError, ValueError, UnicodeError, RecursionError):
        errors.append("tool catalog could not be read")

    seen: dict[str, str] = {}
    for group, item in registry_entries(data):
        identifier = item.get("id")
        path = item.get("path")
        if not identifier or not path:
            errors.append(f"{group}: entry missing id or path")
            continue
        if identifier in seen:
            errors.append(f"duplicate id '{identifier}' in {seen[identifier]} and {group}")
        seen[identifier] = group
        if not (ROOT / path).is_file():
            errors.append(f"{identifier}: missing file {path}")

    for item in data.get("canonical") or []:
        metadata = frontmatter(item["path"])
        if metadata is None:
            errors.append(f"{item['id']}: missing YAML frontmatter")
        elif metadata.get("id") != item["id"]:
            errors.append(f"{item['path']}: frontmatter id does not match manifest id")

    contract = load_yaml_file(
        next(item["path"] for item in data["contracts"] if item["id"] == "zs.contract.skill")
    )
    skill_path = next(
        item["path"] for item in data["canonical"] if item["id"] == "zs.core"
    )
    metadata = frontmatter(skill_path) or {}
    for key in contract.get("required_frontmatter") or []:
        if key not in metadata:
            errors.append(f"{skill_path}: missing frontmatter key '{key}'")
    for key, expected in (contract.get("required_properties") or {}).items():
        if metadata.get(key) != expected:
            errors.append(f"{skill_path}: frontmatter '{key}' must be {expected!r}")
    headings = len(re.findall(r"^## ", read_text(skill_path), flags=re.MULTILINE))
    minimum = contract.get("minimum_level2_headings", 0)
    if headings < minimum:
        errors.append(f"{skill_path}: needs at least {minimum} level-2 headings, found {headings}")

    adapter_contract = load_yaml_file(
        next(item["path"] for item in data["contracts"] if item["id"] == "zs.contract.adapter")
    )
    fragments = adapter_contract.get("forbidden_canonical_fragments") or []
    max_lines = adapter_contract.get("max_lines")
    required_pointer = adapter_contract.get("required_pointer")
    for relative_path in adapter_files():
        text = read_text(relative_path)
        for fragment in fragments:
            if fragment in text:
                errors.append(f"{relative_path}: duplicates canonical text '{fragment}'")
        if relative_path.endswith(".md") and max_lines and len(text.splitlines()) > max_lines:
            errors.append(f"{relative_path}: exceeds adapter limit of {max_lines} lines")
        if required_pointer and relative_path.endswith((".md", ".json", ".toml", ".ts")):
            if required_pointer not in text:
                errors.append(f"{relative_path}: missing pointer '{required_pointer}'")
        if relative_path.endswith(".json"):
            try:
                json.loads(text)
            except json.JSONDecodeError as exc:
                errors.append(f"{relative_path}: invalid JSON ({exc})")
        if relative_path.endswith(".toml"):
            try:
                tomllib.loads(text)
            except tomllib.TOMLDecodeError as exc:
                errors.append(f"{relative_path}: invalid TOML ({exc})")

    for adapter in data.get("adapters") or []:
        path = adapter.get("path")
        if not path or not (ROOT / path).is_file():
            continue
        text = read_text(path)
        if "zs.core" not in text:
            errors.append(f"{path}: adapter must reference 'zs.core'")
        if adapter.get("id") != "repository" and "zs.rules.authorization" not in text:
            errors.append(f"{path}: adapter must reference 'zs.rules.authorization'")

    for item in data.get("contracts") or []:
        template_path = item.get("template")
        if not template_path:
            continue
        fields = item.get("template_fields")
        if not fields:
            fields = load_yaml_file(item["path"]).get("required") or []
        template_text = read_text(template_path)
        for field in fields:
            if "{" + field + "}" not in template_text and "{{ finding." + field + " }}" not in template_text:
                errors.append(f"{template_path}: missing field '{field}'")

    phases = {}
    graph = {}
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        errors.append("manifest: unsupported schema_version")
    for _, item in registry_entries(data, ("workflows",)):
        path, identifier = item.get("path"), item.get("id")
        if not path or not identifier or not (ROOT / path).is_file():
            continue
        try:
            payload = read_local_yaml(ROOT / path)
        except (yaml.YAMLError, ValueError, UnicodeError, RecursionError):
            errors.append(f"{path}: malformed workflow YAML")
            continue
        if not isinstance(payload, dict):
            errors.append(f"{path}: expected a YAML mapping")
        elif identifier == "zs.graph.phases":
            if payload.get("id") != identifier:
                errors.append(f"{path}: YAML ID does not match registry")
            graph = payload
        else:
            phases[identifier] = payload
    errors.extend(audit_metadata(data, graph, phases))

    referenced_ids = set()
    for group in GROUPS:
        for _, item in registry_entries(data, (group,)):
            for key, value in item.items():
                if isinstance(value, str) and value.startswith("zs."):
                    referenced_ids.add(value)
    for identifier in sorted(referenced_ids - set(seen)):
        errors.append(f"unresolved canonical reference '{identifier}'")

    return errors
