from zero_scout.schema_tools import validate_collection

SCHEMA = {
    "top_level_required": ["generated_at", "items"],
    "item_required": ["id"],
    "enums": {"techniques": ["passive", "active_read_only"]},
}


def test_nested_secret_fields_are_rejected():
    data = {
        "generated_at": "2026-12-07T00:00:00Z",
        "items": [{"id": "A1", "metadata": {"apiKey": "do-not-store"}}],
    }
    errors = validate_collection(data, SCHEMA, item_key="items", required_key="item_required")
    assert any("metadata.apiKey" in error for error in errors)


def test_secret_aliases_are_normalized_but_authorization_refs_are_allowed():
    data = {
        "generated_at": "2026-12-07T00:00:00Z",
        "items": [{"id": "A1", "authorization_ref": "program-1", "session_cookie": "secret"}],
    }
    errors = validate_collection(data, SCHEMA, item_key="items", required_key="item_required")
    assert any("session_cookie" in error for error in errors)
    assert not any("authorization_ref" in error for error in errors)


def test_list_enum_values_are_validated_individually():
    valid = {
        "generated_at": "2026-12-07T00:00:00Z",
        "items": [{"id": "A1", "techniques": ["passive", "active_read_only"]}],
    }
    invalid = {
        "generated_at": "2026-12-07T00:00:00Z",
        "items": [{"id": "A1", "techniques": ["passive", "credential_guessing"]}],
    }
    assert validate_collection(valid, SCHEMA, item_key="items", required_key="item_required") == []
    errors = validate_collection(invalid, SCHEMA, item_key="items", required_key="item_required")
    assert any("credential_guessing" in error for error in errors)


def test_missing_ids_do_not_create_duplicate_none_errors():
    data = {
        "generated_at": "2026-12-07T00:00:00Z",
        "items": [{}, {}],
    }
    errors = validate_collection(data, SCHEMA, item_key="items", required_key="item_required")
    assert not any("duplicate id 'None'" in error for error in errors)
