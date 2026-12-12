"""Verify structural coverage and honest review status, not technical certification."""
from collections import Counter

from zero_scout.manifest import load_manifest
from zero_scout.validate import frontmatter, load_yaml_file, read_text


def test_domain_assurance_studies_are_registered_and_discoverable():
    rows = [r for r in load_manifest()["references"] if r["id"].startswith("zs.ref.vuln.deep.")]
    assert len(rows) == 50
    assert Counter(r["id"].split(".")[4] for r in rows) == {
        "web": 10, "api": 10, "network": 10, "iot": 10, "mobile": 10}
    index = read_text("references/vuln/CLASS-INDEX.md")
    coverage = {r["playbook"]: r for r in load_yaml_file("references/standards/COVERAGE-MATRIX.yaml")["coverage"]}
    for row in rows:
        metadata = frontmatter(row["path"])
        assert metadata["review_status"] == "pending-independent-review"
        assert metadata["depth_target"] == coverage[row["id"]]["depth_target"] == 4
        assert row["id"] in index
        content = read_text(row["path"])
        assert "Primary expert-maintained reference:" in content
        assert metadata["case_evidence_status"] == "documented-public-record"
        assert metadata["case_relation"] in ("direct", "related")
        assert "## Real-world Case Studies" in content and "fictional" not in content.lower()
        assert "independent reviewer not assigned" in content
