from zero_scout.manifest import load_manifest
from zero_scout.validate import frontmatter, read_text

FOUNDATIONS = {
    "zs.ref.foundaries.boundaries": "Security Boundaries",
    "zs.ref.foundations.trust": "Trust Model",
    "zs.ref.foundations.threat-model": "Threat Modeling",
    "zs.ref.foundations.invariants": "Security Invariants",
    "zs.ref.foundations.evidence": "Evidence Quality",
}


def test_foundations_are_canonical_and_substantive():
    paths = {row["id"]: row["path"] for row in load_manifest()["references"]}
    for identifier, heading in FOUNDATIONS.items():
        metadata = frontmatter(paths[identifier])
        assert metadata["id"] == identifier
        assert metadata["canonical_source"] is True
        text = read_text(paths[identifier])
        assert heading in text
        assert len(text.splitlines()) >= 20


def test_standards_catalog_has_no_generated_urls():
    text = read_text("references/standards/SOURCES.yaml")
    assert "http://" not in text and "https://" not in text
    assert "MITRE-CWE" in text and "OWASP-ASVS" in text and "NIST-SSDF" in text


def test_platform_and_framework_contexts_exist():
    paths = {row["id"]: row["path"] for row in load_manifest()["references"]}
    for identifier in (
        "zs.ref.platform.android", "zs.ref.platform.ios",
        "zs.ref.platform.containers", "zs.ref.platform.cloud",
        "zs.ref.framework.python", "zs.ref.framework.javascript",
        "zs.ref.framework.php", "zs.ref.framework.golang",
        "zs.ref.framework.java", "zs.ref.framework.dotnet",
    ):
        assert paths[identifier].endswith("README.md")
        assert "canonical_source: true" in read_text(paths[identifier])
