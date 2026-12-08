from zero_scout.manifest import load_manifest
from zero_scout.validate import load_yaml_file


def registry():
    return load_yaml_file("references/taxonomy/CLASS-REGISTRY.yaml")


def test_registry_ids_and_aliases_are_consistent():
    data = registry()
    ids = {row["id"] for row in data["registry"]}
    assert len(ids) == len(data["registry"])
    aliases = load_yaml_file("references/taxonomy/CLASS-ALIASES.yaml")["aliases"]
    assert set(aliases.values()) <= ids
    assert len(aliases) == len(set(aliases))


def test_cwe_mapping_targets_registered_classes():
    ids = {row["id"] for row in registry()["registry"]}
    mapping = load_yaml_file("references/taxonomy/CWE-MAPPING.yaml")["mapping"]
    for cwe, classes in mapping.items():
        assert cwe.startswith("CWE-")
        assert set(classes) <= ids
        declared = {cwe for row in registry()["registry"] for cwe in row["cwe"]}
        assert cwe in declared


def test_shared_cwe_is_not_treated_as_identity():
    mapping = load_yaml_file("references/taxonomy/CWE-MAPPING.yaml")["mapping"]
    assert len(mapping["CWE-862"]) > 1
    notes = " ".join(registry()["notes"])
    assert "differing in root cause" in notes


def test_publication_status_is_not_a_vulnerability_class():
    row = next(item for item in registry()["registry"] if item["id"] == "CL-NDAY")
    assert row["cwe"] == []
    assert row["boundary"] == "cross-cutting"
    registered = {item["id"] for item in load_manifest()["references"]}
    assert {"zs.ref.taxonomy.registry", "zs.ref.taxonomy.aliases", "zs.ref.taxonomy.cwe"} <= registered
