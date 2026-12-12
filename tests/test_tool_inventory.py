from copy import deepcopy

from zero_scout import tool_inventory as ti


def test_catalog_has_twenty_categories_and_at_least_five_memberships_each():
    data = ti.load_catalog()
    assert ti.validate_catalog(data) == []
    assert len(data["categories"]) == 20
    for category in data["categories"]:
        assert sum(category in row["categories"] for row in data["tools"]) >= 5


def test_duplicate_identity_rejected():
    data = ti.load_catalog()
    data["tools"].append(deepcopy(data["tools"][0]))
    assert any("duplicate id" in e for e in ti.validate_catalog(data))


def test_minimum_membership_is_enforced():
    data = ti.load_catalog()
    data["tools"] = [r for r in data["tools"] if r["id"] != "nmap"]
    assert any("fewer than five" in e for e in ti.validate_catalog(data))


def test_category_has_no_five_entry_ceiling():
    data = ti.load_catalog()
    assert sum("source-code-audit" in row["categories"] for row in data["tools"]) > 5
    extra = deepcopy(data["tools"][0])
    extra.update(id="synthetic-extra", name="Synthetic extra", executable_hint=None)
    data["tools"].append(extra)
    assert ti.validate_catalog(data) == []


def test_command_and_runtime_claim_not_allowed():
    data = ti.load_catalog()
    data["tools"][0]["install_command"] = "unsupported"
    data["tools"][0]["execution"] = "enabled"
    errors = ti.validate_catalog(data)
    assert any("unsupported" in e for e in errors)
    assert any("runtime approval" in e for e in errors)


def test_inventory_does_not_execute(monkeypatch):
    import subprocess
    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected process execution")
    monkeypatch.setattr(subprocess, "Popen", forbidden)
    monkeypatch.setattr(ti.shutil, "which", lambda name: "/example/bin/" + name if name == "pandoc" else None)
    result = ti.inventory()
    states = {x["id"]: x["presence"] for x in result["tools"]}
    assert states["pandoc"] == "path-entry-found-unverified"
    assert states["nmap"] == "not-found-on-path"
    assert states["burp-suite"] == "manual-review-required"
    assert result["execution"] == "not-integrated"
    assert result["environment"]["compatibility"] == "not-verified"


def test_malformed_catalog_fails_closed():
    data = ti.load_catalog()
    data["tools"][0]["categories"] = [[]]
    assert ti.validate_catalog(data)
    data = ti.load_catalog()
    data["tools"][0]["executable_hint"] = "../unsafe"
    assert ti.validate_catalog(data)


def test_burp_memberships():
    row = next(r for r in ti.load_catalog()["tools"] if r["id"] == "burp-suite")
    assert set(row["categories"]) == {"web-security", "api-security"}
    assert row["interface"] == "gui-mcp"
    assert row["execution"] == "not-integrated"
