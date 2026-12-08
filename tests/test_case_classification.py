from zero_scout.validate import load_yaml_file

CASES = [
    ("IDOR in export endpoint", "idor", "CL-AUTHZ-OBJECT"),
    ("BOLA on API route", "bola", "CL-AUTHZ-OBJECT"),
    ("missing authorization on admin function", "missing-authorization", "CL-AUTHZ-FUNCTION"),
    ("session fixation after login", "session-fixation", "CL-AUTH-SESSION"),
    ("server fetch of internal URL", "ssrf", "CL-SSRF"),
    ("stored script in profile", "stored-xss", "CL-XSS"),
    ("unsafe pickle load", "unsafe-deserialization", "CL-DESERIALIZATION"),
    ("double redemption of coupon", "toctou", "CL-RACE"),
    ("dependency confusion", "dependency-confusion", "CL-SUPPLY"),
]


def test_synthetic_cases_map_to_registry_classes():
    aliases = load_yaml_file("references/taxonomy/CLASS-ALIASES.yaml")["aliases"]
    registry = {row["id"] for row in load_yaml_file("references/taxonomy/CLASS-REGISTRY.yaml")["registry"]}
    for label, alias, expected in CASES:
        assert aliases[alias] == expected, label
        assert expected in registry


def test_related_terms_are_not_merged_into_one_class():
    aliases = load_yaml_file("references/taxonomy/CLASS-ALIASES.yaml")["aliases"]
    assert aliases["idor"] == aliases["bola"] == "CL-AUTHZ-OBJECT"
    assert aliases["broken-access-control"] == "CL-AUTHZ-FUNCTION"
    assert aliases["idor"] != aliases["broken-access-control"]
