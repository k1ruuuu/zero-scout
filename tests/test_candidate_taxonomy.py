from copy import deepcopy

import pytest

from test_vuln_research import VALID_CANDIDATES
from zero_scout.candidates import validate_candidates
from zero_scout.taxonomy import classification_index, resolve_class


def candidate(value, status="observed"):
    data = deepcopy(VALID_CANDIDATES)
    data["candidates"][0].update({"class": value, "status": status})
    return data


@pytest.mark.parametrize("value", ["CL-AUTHZ-OBJECT", "IDOR / BOLA", "idor", "  BOLA  "])
def test_supported_legacy_and_canonical_class(value):
    assert resolve_class(value) == "CL-AUTHZ-OBJECT"
    assert validate_candidates(candidate(value)) == []


@pytest.mark.parametrize("value", ["unknown class", "CL-NDAY", "zero-day", None, [], 3])
def test_unknown_or_nonclass_value_is_rejected(value):
    assert any("class" in error for error in validate_candidates(candidate(value)))


def test_unclassified_stays_unconfirmed():
    assert validate_candidates(candidate("CL-UNCLASSIFIED", "hypothesis")) == []
    assert validate_candidates(candidate("CL-UNCLASSIFIED"))


def test_registry_has_distinct_xml_and_object_classes():
    index = classification_index()
    assert resolve_class("xxe", index) == "CL-XXE"
    assert resolve_class("unsafe-deserialization", index) == "CL-DESERIALIZATION"
