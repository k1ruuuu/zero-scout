"""Structural checks for source-linked CWE study drafts, not technical certification."""
from collections import Counter
import re

from zero_scout.manifest import load_manifest
from zero_scout.validate import frontmatter, load_yaml_file, read_text


def test_cwe_study_registry_coverage_and_provenance():
    rows = [r for r in load_manifest()["references"] if r["id"].startswith("zs.ref.vuln.cwe.")]
    assert len(rows) == 80
    assert len({r["id"] for r in rows}) == 80
    assert Counter(r["path"].split("/")[3] for r in rows) == {
        "input-numeric": 10, "memory-resource": 10, "authentication-session": 10,
        "authorization-access": 10, "data-privacy": 10, "crypto-trust": 10,
        "concurrency-lifecycle": 10, "supply-config": 10}
    coverage = {r["playbook"]: r for r in load_yaml_file("references/standards/COVERAGE-MATRIX.yaml")["coverage"]}
    index = read_text("references/vuln/CLASS-INDEX.md")
    for row in rows:
        n = row["id"].rsplit(".", 1)[-1]
        assert re.fullmatch(r"[0-9]+", n)
        assert row["id"] in index
        metadata = frontmatter(row["path"])
        assert metadata["review_status"] == "pending-independent-review"
        assert metadata["depth_target"] == coverage[row["id"]]["depth_target"] == 4
        assert coverage[row["id"]]["standards"] == ["MITRE-CWE"]
        content = read_text(row["path"])
        assert f"https://cwe.mitre.org/data/definitions/{n}.html" in content
        assert metadata["case_evidence_status"] == "documented-public-record"
        assert metadata["case_record"].startswith("CVE-")
        assert "## Real-world Case Studies" in content and "fictional" not in content.lower()
        assert "Independent reviewer: not assigned" in content
