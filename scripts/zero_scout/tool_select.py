"""Offline tool selection from the descriptive catalog and local inventory."""
from __future__ import annotations

from .schema_tools import load_yaml
from .tool_inventory import inventory, load_catalog, validate_catalog
from .tool_permissions import allows


def select(data: object, *, db=None, at=None) -> dict:
    if (not isinstance(data, dict) or set(data) != {"schema_version", "authorization_ref", "categories"}
            or type(data["schema_version"]) is not int or data["schema_version"] != 1):
        raise ValueError("selection request requires schema_version 1, authorization_ref and categories")
    categories = data["categories"]
    if not isinstance(categories, list) or not categories or any(not isinstance(c, str) for c in categories):
        raise ValueError("categories must be a nonempty string list")
    if not isinstance(data["authorization_ref"], str) or not data["authorization_ref"].strip():
        raise ValueError("authorization_ref must be a nonempty string")
    catalog = load_catalog()
    errors = validate_catalog(catalog)
    if errors:
        raise ValueError("; ".join(errors))

    present = {row["id"] for row in inventory(catalog)["tools"]
               if row["presence"] == "path-entry-found-unverified"}
    wanted = set(categories)
    candidates = []
    for row in catalog["tools"]:
        overlap = wanted & set(row["categories"])
        if not overlap:
            continue
        permitted = db is None or allows(db, row["id"], "select", data["authorization_ref"], at=at)
        candidates.append({
            "id": row["id"],
            "name": row["name"],
            "matched_categories": sorted(overlap),
            "path_present": row["id"] in present,
            "permission": "granted" if permitted else "denied",
            "review_status": row["review_status"],
        })
    candidates.sort(key=lambda item: (item["permission"] != "granted",
                                      not item["path_present"], item["id"]))
    return {
        "schema_version": 1,
        "authorization_ref": data["authorization_ref"],
        "candidates": candidates,
        "selected": [item["id"] for item in candidates if item["permission"] == "granted"],
        "execution": False,
        "targets_contacted": [],
        "authorization_granted": False,
    }


def load(path):
    return load_yaml(path)
