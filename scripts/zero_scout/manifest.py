from __future__ import annotations

from pathlib import Path

from .local_input import read_local_yaml

ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = ROOT / ".agents" / "manifest.yaml"

GROUPS = ("canonical", "workflows", "references", "contracts", "adapters")


def load_manifest(path: Path = MANIFEST_PATH) -> dict:
    data = read_local_yaml(path)
    if not isinstance(data, dict):
        raise ValueError("manifest must be a mapping")
    return data


def registry_entries(data: dict, groups: tuple[str, ...] = GROUPS):
    for group in groups:
        for item in data.get(group) or []:
            yield group, item
