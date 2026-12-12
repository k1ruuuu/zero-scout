from zero_scout.manifest import load_manifest
from zero_scout.validate import load_yaml_file, read_text


def registered_references():
    return {row["id"] for row in load_manifest()["references"]}


def test_provider_mapping_is_registered_and_valid():
    data = load_yaml_file("references/taxonomy/PROVIDER-MAPPING.yaml")
    assert data["schema_version"] == 1
    ids = [row["id"] for row in data["providers"]]
    assert len(ids) == len(set(ids))
    assert {"aws", "azure", "gcp", "kubernetes", "android", "ios"} <= set(ids)
    known = registered_references()
    for row in data["providers"]:
        assert set(row["assurance"]) <= known
        assert row["identity_model"] and row["hierarchy"] and row["version_note"]


def test_framework_mapping_requires_pinned_version_evidence():
    data = load_yaml_file("references/taxonomy/FRAMEWORK-VERSIONS.yaml")
    assert data["schema_version"] == 1
    ids = [row["id"] for row in data["frameworks"]]
    assert len(ids) == len(set(ids))
    assert {"python", "django", "flask", "node-express", "nextjs", "php-laravel",
            "golang", "java-spring", "dotnet"} <= set(ids)
    known = registered_references()
    for row in data["frameworks"]:
        assert row["version_sensitive"]
        assert set(row["assurance"]) <= known
    assert "without a pinned version" in " ".join(data["rules"])


def test_index_lists_new_mappings():
    index = read_text("references/INDEX.md")
    assert "zs.ref.taxonomy.providers" in index
    assert "zs.ref.taxonomy.frameworks" in index
