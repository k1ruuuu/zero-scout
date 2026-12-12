"""Integrity checks for draft defensive knowledge, not technical certification."""
from collections import Counter

from zero_scout.manifest import load_manifest
from zero_scout.validate import frontmatter, read_text, load_yaml_file


def test_assurance_expansion_inventory():
    rows = [r for r in load_manifest()["references"] if r["id"].startswith("zs.ref.vuln.assurance-")]
    assert len(rows) == 130
    counts = Counter(r["path"].split("/")[-2] for r in rows)
    assert len(counts) == 13
    assert set(counts.values()) == {10}
    for row in rows:
        metadata = frontmatter(row["path"])
        assert metadata["id"] == row["id"]
        assert metadata["review_status"] == "independent-review-pending"
        assert metadata["depth_target"] == 4
        assert "Synthetic case (author-created, not a published incident)" in read_text(row["path"])
    coverage = load_yaml_file("references/standards/COVERAGE-MATRIX.yaml")["coverage"]
    assert all(r.get("review_status") == "independent-review-pending"
               for r in coverage if r["playbook"].startswith("zs.ref.vuln.assurance-"))
