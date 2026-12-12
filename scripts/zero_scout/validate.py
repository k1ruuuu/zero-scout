from __future__ import annotations

import re

import yaml

from .manifest import GROUPS, ROOT, load_manifest, registry_entries
from .local_input import read_local_yaml
from .phase_metadata import audit_metadata
from .tool_inventory import load_catalog, validate_catalog

FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)


def read_text(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8")


def load_yaml_file(relative_path: str) -> dict:
    return yaml.safe_load(read_text(relative_path)) or {}


def frontmatter(relative_path: str) -> dict | None:
    match = FRONTMATTER.match(read_text(relative_path))
    if not match:
        return None
    return yaml.safe_load(match.group(1)) or {}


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
