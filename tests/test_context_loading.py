from zero_scout.manifest import load_manifest
from zero_scout.validate import load_yaml_file, read_text


def test_surface_types_route_to_entry_and_deep_dive_playbooks():
    index = read_text("references/vuln/CLASS-INDEX.md")
    for surface in ("mobile_surface", "iot_surface", "websocket", "dependency", "token", "xml"):
        assert f"`{surface}`" in index


def test_v02_loads_taxonomy_and_all_playbooks():
    workflow = load_yaml_file("workflows/vuln-research.yaml")
    references = next(step for step in workflow["steps"] if step["id"] == "V02")["references"]
    assert "zs.ref.taxonomy.registry" in references
    assert len([item for item in references if item.startswith("zs.ref.vuln.")]) == 16


def test_platform_and_framework_contexts_include_control_and_regression_guidance():
    for identifier in ("zs.ref.platform.android", "zs.ref.framework.python"):
        path = next(row["path"] for row in load_manifest()["references"] if row["id"] == identifier)
        text = read_text(path)
        assert len(text.splitlines()) >= 20
        assert "regression" in text.lower()
        assert "zs.ref.vuln." in text or "PATTERNS.md" in text
