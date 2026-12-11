from copy import deepcopy
import json

import pytest

from zero_scout.cli import main
from zero_scout.evaluation import score, compare
from zero_scout.local_input import read_local_yaml
from zero_scout.manifest import ROOT

FIXTURES = ROOT / "resources/local-fixtures"


def inputs():
    return tuple(read_local_yaml(FIXTURES / f"evaluation-{name}.json")
                 for name in ("cases", "answers", "predictions"))


def test_missing_and_unsupported_confirmation_count():
    report = score(*inputs())
    assert report["total"] == 12
    assert report["correct"] == 2
    assert report["missing"] == 9
    assert report["unsupported_confirmation_count"] == 1
    assert report["missed_defect_count"] == 2
    assert report["accuracy"] == 2 / 12
    assert not report["model_invoked"]
    assert not report["independent_holdout_verified"]
    assert sum(sum(row.values()) for row in report["confusion_matrix"].values()) == 12


def test_paired_comparison():
    cases, answers, baseline = inputs()
    perfect = {"schema_version": 1, "predictions": deepcopy(answers["answers"])}
    report = compare(cases, answers, baseline, perfect)
    assert report["assisted"]["correct"] == 12
    assert report["accuracy_delta"] == 10 / 12
    assert report["unsupported_confirmation_delta"] == -1
    assert not report["causal_effect_established"]


@pytest.mark.parametrize("mutation", ["unknown", "duplicate", "bad-label", "missing-answer", "real-provenance"])
def test_bad_input(mutation):
    cases, answers, predictions = inputs()
    if mutation == "unknown":
        predictions["predictions"][0]["id"] = "unknown"
    elif mutation == "duplicate":
        predictions["predictions"].append(predictions["predictions"][0])
    elif mutation == "bad-label":
        predictions["predictions"][0]["disposition"] = "invented"
    elif mutation == "missing-answer":
        answers["answers"].pop()
    else:
        cases["cases"][0]["provenance"] = "real"
    with pytest.raises(ValueError):
        score(cases, answers, predictions)


def test_cli(capsys):
    paths = [str(FIXTURES / f"evaluation-{name}.json") for name in ("cases","answers","predictions")]
    assert main(["eval-score", *paths]) == 0
    assert json.loads(capsys.readouterr().out) == score(*inputs())
