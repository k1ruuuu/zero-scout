import json

import yaml

from zero_scout.manifest import ROOT
from zero_scout.validate import read_text

FORBIDDEN = (
    "import subprocess", "from subprocess", "import socket", "import requests",
    "import httpx", "urllib.request", "http.client", "os.system", "Popen(",
)


def tool_modules():
    path = ROOT / "scripts/zero_scout"
    return sorted(path.glob("tool_*.py"))


def test_tool_modules_have_no_execution_or_network_primitives():
    modules = tool_modules()
    assert len(modules) >= 5
    for module in modules:
        text = module.read_text(encoding="utf-8")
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


def test_status_document_keeps_active_capability_out_of_scope():
    status = read_text("docs/ZSTE-STATUS.md")
    for component in ("Installer", "Dynamic selection", "Burp MCP"):
        assert component in status
    assert "Not implemented" in status and "Not connected" in status


def test_cli_has_no_install_or_scan_commands():
    text = read_text("scripts/zero_scout/cli.py")
    assert "add_parser(\"install" not in text
    assert "add_parser(\"scan" not in text
