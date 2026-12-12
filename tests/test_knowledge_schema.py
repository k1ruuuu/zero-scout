from zero_scout.manifest import load_manifest
from zero_scout.validate import frontmatter, read_text, load_yaml_file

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


def test_standards_catalog_has_authoritative_https_sources():
    from urllib.parse import urlparse
    sources = load_yaml_file("references/standards/SOURCES.yaml")["sources"]
    domains = {"cwe.mitre.org", "asvs.owasp.org", "owasp.org", "mas.owasp.org",
               "cheatsheetseries.owasp.org", "csrc.nist.gov", "nvd.nist.gov", "github.com",
               "datatracker.ietf.org", "pages.nist.gov"}
    for row in sources:
        url = urlparse(row["url"])
        assert url.scheme == "https" and url.hostname in domains
        assert row["version_note"]
    assert {"MITRE-CWE", "OWASP-ASVS", "NIST-SSDF"} <= {row["id"] for row in sources}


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
