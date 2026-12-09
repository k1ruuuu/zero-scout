"""Educational local models of owner-defined controls.

No real services, network calls, credentials, or external systems.
Passing these tests demonstrates only the stated synthetic invariant.
"""
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from hashlib import sha256

import pytest


@pytest.mark.parametrize("role,expected", [
    ("owner", True), ("collaborator", True), ("unrelated", False),
    ("other-tenant", False), ("expired", False),
])
def test_synthetic_authorization_matrix(role, expected):
    grants = {"owner": {"read", "edit"}, "collaborator": {"read"}}
    assert ("read" in grants.get(role, set())) is expected


def test_authorization_write_is_separate_from_read():
    grants = {"owner": {"read", "edit"}, "collaborator": {"read"}}
    assert "edit" in grants["owner"]
    assert "edit" not in grants["collaborator"]


@pytest.mark.parametrize("revoked,age,expected", [
    (False, 0, True), (False, 60, False), (True, 0, False),
])
def test_session_policy_at_fixed_clock(revoked, age, expected):
    now = datetime(2030, 1, 1, tzinfo=timezone.utc)
    issued = now - timedelta(minutes=age)
    assert (not revoked and now < issued + timedelta(minutes=60)) is expected


def test_api_field_policy_preserves_intended_data():
    row = {"title": "Synthetic product", "internal_cost": 50}
    visible = {key: row[key] for key in ("title",)}
    assert visible == {"title": "Synthetic product"}
    assert "internal_cost" not in visible


def test_business_money_uses_authoritative_decimal_prices():
    catalog = {"item": Decimal("12.35")}
    total = catalog["item"] * 3
    assert total == Decimal("37.05")


def test_single_use_ledger_model():
    ledger = {}
    for event in ("synthetic-operation-1", "synthetic-operation-1"):
        ledger.setdefault(event, Decimal("5.00"))
    assert len(ledger) == 1
    assert sum(ledger.values()) == Decimal("5.00")


@pytest.mark.parametrize("record,expected", [
    ({"name": "demo"}, True), ({"name": "demo", "unknown": 1}, False),
    ({"name": 1}, False),
])
def test_data_only_contract(record, expected):
    valid = set(record) == {"name"} and isinstance(record["name"], str)
    assert valid is expected


def test_mock_xml_resolution_policy_denies_external_resources():
    approved = {"local-schema": "synthetic schema"}
    assert approved.get("local-schema") == "synthetic schema"
    assert approved.get("unapproved-resource") is None


def test_mock_network_policy_distinguishes_service_and_management():
    approved = {("client", "status"), ("administrator", "management")}
    assert ("client", "status") in approved
    assert ("client", "management") not in approved


def test_mobile_sharing_is_explicit():
    sharing = {"group-demo": {"public-help"}}
    assert "public-help" in sharing["group-demo"]
    assert "private-note" not in sharing["group-demo"]


def test_iot_transfer_revokes_old_owner_in_model():
    ownership = {"device-demo": "owner-a"}
    ownership["device-demo"] = "owner-b"
    assert ownership["device-demo"] == "owner-b"
    assert ownership["device-demo"] != "owner-a"


def test_cloud_policy_scopes_public_data():
    public = {"synthetic-brochure"}
    assert "synthetic-brochure" in public
    assert "synthetic-private-report" not in public


def test_artifact_identity_depends_on_content():
    approved = sha256(b"synthetic approved artifact").hexdigest()
    assert sha256(b"synthetic approved artifact").hexdigest() == approved
    assert sha256(b"synthetic different artifact").hexdigest() != approved


@pytest.mark.parametrize("patch_state,expected", [
    ("unknown", "insufficient-evidence"),
    ("verified-fixed", "fixed-component-metadata"),
    ("verified-affected", "affected-component-metadata"),
])
def test_advisory_metadata_does_not_claim_deployment_impact(patch_state, expected):
    states = {
        "unknown": "insufficient-evidence",
        "verified-fixed": "fixed-component-metadata",
        "verified-affected": "affected-component-metadata",
    }
    assert states[patch_state] == expected
    assert states[patch_state] != "confirmed-vulnerability"
