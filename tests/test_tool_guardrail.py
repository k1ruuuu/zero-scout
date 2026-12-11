import json

import yaml

from zero_scout.manifest import ROOT
from zero_scout.validate import read_text

FORBIDDEN = (
    "import subprocess", "from subprocess", "import socket", "import requests",
    "import httpx", "urllib.request", "http.client", "os.system", "Popen(",
)
EXECUTION_MODULES = {"tool_actions.py", "tool_mcp.py", "tool_hosts.py"}


def tool_modules():
    path = ROOT / "scripts/zero_scout"
    return sorted(path.glob("tool_*.py"))


def test_execution_is_confined_to_named_modules():
    modules = tool_modules()
    assert len(modules) >= 9
    for module in modules:
        text = module.read_text(encoding="utf-8")
        if module.name in EXECUTION_MODULES:
            assert "subprocess" in text
            assert "allows(" in text or "from .tool_permissions import allows" in text
            assert "shell=True" not in text
        else:
            for token in FORBIDDEN:
                assert token not in text, (module.name, token)


def test_catalog_is_descriptive_only():
    catalog = json.loads(read_text("tools/catalog.json"))
    for row in catalog["tools"]:
        assert row["installation"] == "manual-review-only"
        assert row["execution"] == "not-integrated"
        assert row["review_status"] == "unverified"
        assert row["version"] is None


def test_integration_slots_remain_contract_only():
    tools = yaml.safe_load(read_text("integrations/tools.yaml"))
    assert len(tools["tools"]) == 10
    assert all(row["status"] == "contract-only" for row in tools["tools"])


def test_status_document_tracks_implemented_and_unverified_parts():
    status = read_text("docs/ZSTE-STATUS.md")
    assert "Implemented offline dependency closure resolver" in status
    assert "Native descriptor and client implemented" in status
    assert "Dry-run planner and permission-gated runner implemented" in status
    assert "no model reasoning proof" in " ".join(status.split()).casefold()


def test_cli_exposes_execution_only_with_explicit_flags():
    text = read_text("scripts/zero_scout/cli.py")
    assert "--execute" in text
    assert "tools-apply" in text and "tools-burp" in text and "hosts-check" in text
