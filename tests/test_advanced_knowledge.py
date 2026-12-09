import json
import re

from zero_scout.manifest import load_manifest
from zero_scout.validate import load_yaml_file, read_text


def coverage():
    return {row["playbook"] for row in load_yaml_file(
        "references/standards/COVERAGE-MATRIX.yaml")["coverage"]}


def test_advanced_sections_and_control_specific_rows():
    references = {row["id"]: row["path"] for row in load_manifest()["references"]}
    for identifier in coverage():
        text = read_text(references[identifier])
        assert "### Advanced mechanism and trust model" in text, identifier
        assert "### Worked assurance case" in text, identifier
        assert "### Acceptance and regression contract" in text, identifier
        section = text.split("### Advanced control assurance", 1)[1].split("## Evidence Requirements", 1)[0]
        rows = [line for line in section.splitlines() if line.startswith("| ")][1:]
        assert len(rows) >= 6, identifier
        assert len(set(rows)) == len(rows)
        for row in rows:
            cells = [cell.strip() for cell in row.strip("|").split("|")]
            assert len(cells) == 3 and all(cells), (identifier, row)
        assert re.search(r"https://", text), identifier


def test_case_bank_and_answer_key_cover_every_playbook():
    cases = json.loads(read_text("references/case-studies/advanced-cases.json"))
    keys = json.loads(read_text("references/case-studies/advanced-answer-key.json"))
    assert cases["schema_version"] == keys["schema_version"] == 1
    assert cases["synthetic"] is True
    prompts = cases["cases"]
    answers = {row["id"]: row for row in keys["answers"]}
    assert len(answers) == len(keys["answers"]) == len(prompts)
    assert {row["playbook"] for row in prompts} == coverage()
    assert len({row["id"] for row in prompts}) == len(prompts)
    assert set(answers) == {row["id"] for row in prompts}
    allowed = {"expected-behavior", "control-holds-in-fixture",
               "control-defect-in-fixture", "insufficient-evidence"}
    for case in prompts:
        assert case["policy"] and case["question"]
        assert "decision" not in case
        evidence_ids = {row["id"] for row in case["evidence"]}
        assert len(evidence_ids) == len(case["evidence"]) >= 2
        assert all(row["text"] for row in case["evidence"])
        key = answers[case["id"]]
        assert key["decision"] in allowed and key["review_reason"]
        assert set(key["evidence_ids"]) <= evidence_ids
        assert key["evidence_ids"]
