"""Illustrative defensive control tests; no targets, networking or real data."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from html import escape
import sqlite3
from unittest.mock import Mock

import pytest


@dataclass(frozen=True)
class ProjectPolicy:
    tenant: str
    owner: str
    collaborators: frozenset[str]

    def can_read(self, tenant: str, subject: str) -> bool:
        return tenant == self.tenant and (
            subject == self.owner or subject in self.collaborators
        )


@pytest.mark.parametrize("tenant,subject,expected", [
    ("demo-a", "owner", True),
    ("demo-a", "collaborator", True),
    ("demo-a", "unrelated", False),
    ("demo-b", "owner", False),
])
def test_synthetic_project_read_policy(tenant, subject, expected):
    policy = ProjectPolicy("demo-a", "owner", frozenset({"collaborator"}))
    assert policy.can_read(tenant, subject) is expected


def test_removed_collaborator_is_denied():
    before = ProjectPolicy("demo-a", "owner", frozenset({"collaborator"}))
    after = ProjectPolicy("demo-a", "owner", frozenset())
    assert before.can_read("demo-a", "collaborator")
    assert not after.can_read("demo-a", "collaborator")
    assert after.can_read("demo-a", "owner")


def active_session(now, expires_at, revoked):
    return not revoked and now < expires_at


@pytest.mark.parametrize("seconds,revoked,expected", [
    (60, False, True),
    (0, False, False),
    (-1, False, False),
    (60, True, False),
])
def test_synthetic_session_lifecycle(seconds, revoked, expected):
    now = datetime(2026, 12, 1, tzinfo=timezone.utc)
    assert active_session(now, now + timedelta(seconds=seconds), revoked) is expected


def test_synthetic_price_uses_owner_approved_catalog():
    catalog = {"demo-item": Decimal("12.50")}
    order = [("demo-item", 2)]
    total = sum((catalog[item] * quantity for item, quantity in order), Decimal("0"))
    assert total == Decimal("25.00")


def test_synthetic_ledger_duplicate_delivery_preserves_final_state():
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE ledger (operation_id TEXT PRIMARY KEY, cents INTEGER NOT NULL)")
        for operation in ["demo-001", "demo-001", "demo-002"]:
            with db:
                db.execute("INSERT INTO ledger VALUES (?, ?) ON CONFLICT(operation_id) DO NOTHING",
                           (operation, 100))
        assert db.execute("SELECT count(*), sum(cents) FROM ledger").fetchone() == (2, 200)


def test_synthetic_html_text_encoding_preserves_text_semantics():
    # This checks a text-context encoder, not a browser, DOM or all rendering contexts.
    assert escape("A & B < C") == "A &amp; B &lt; C"
    assert escape("plain text") == "plain text"


def project_settings(data):
    if set(data) != {"display_name"} or not isinstance(data["display_name"], str):
        raise ValueError("settings schema mismatch")
    return {"display_name": data["display_name"]}


def test_synthetic_data_only_mapping_rejects_unapproved_fields():
    assert project_settings({"display_name": "demo"}) == {"display_name": "demo"}
    with pytest.raises(ValueError):
        project_settings({"display_name": "demo", "other": True})


def resolve_local_schema(name, schemas, resolver):
    # Example application-owned resource selection; not a real XML parser.
    if name not in schemas:
        raise ValueError("schema not approved")
    return resolver(schemas[name])


def test_synthetic_resource_policy_never_calls_resolver_for_unapproved_name():
    resolver = Mock(return_value="synthetic schema")
    with pytest.raises(ValueError):
        resolve_local_schema("other", {"demo": "schema-01"}, resolver)
    resolver.assert_not_called()
    assert resolve_local_schema("demo", {"demo": "schema-01"}, resolver) == "synthetic schema"
    resolver.assert_called_once_with("schema-01")
