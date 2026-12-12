"""Case source integrity, not an independent fact review."""
import json
from urllib.parse import urlparse

from zero_scout.manifest import load_manifest
from zero_scout.validate import read_text, frontmatter


def test_every_new_study_has_one_documented_case_record():
    cases = json.loads(read_text("references/standards/CASE-PROVENANCE.json"))["cases"]
    rows = {r["id"]: r["path"] for r in load_manifest()["references"]
            if r["id"].startswith(("zs.ref.vuln.cwe.", "zs.ref.vuln.deep."))}
    assert len(cases) == len(rows) == 130
    assert {c["playbook"] for c in cases} == set(rows)
    for case in cases:
        path = rows[case["playbook"]]
        body = read_text(path)
        meta = frontmatter(path)
        assert meta["case_record"] == case["record"]
        assert meta["case_source"] == case["source"]
        assert meta["case_relation"] == case["relation"]
        assert case["record"] in body and case["source"] in body
        assert urlparse(case["source"]).scheme == "https"
        assert urlparse(case["classification_source"]).scheme == "https"
        assert "## Real-world Case Studies" in body
        assert "## Lab Case Studies" not in body
        assert "fictional" not in body.lower() and "fictitious" not in body.lower()
        assert meta["review_status"] == "pending-independent-review"
