import json

import pytest

from zero_scout.mcp_metadata import inspect_config
from zero_scout.cli import main


@pytest.mark.parametrize("name,content,shape", [
    ("settings.json", '{"mcpServers":{"burp":{"command":"synthetic","args":["private-value"]}}}', "mcpServers"),
    ("config.toml", '[mcp_servers.burp]\nurl="https://example.invalid/private-value"\n', "mcp_servers"),
    ("settings.json", '{"mcp":{"servers":{"burp":{"url":"https://example.invalid/private-value"}}}}', "mcp.servers"),
    ("settings.yaml", 'server_command: [synthetic, private-value]\n', "zero-scout-operator"),
])
def test_metadata_only(tmp_path, name, content, shape, capsys):
    path = tmp_path / name
    path.write_text(content)
    report = inspect_config(path)
    assert report["container_shape"] == shape
    assert report["burp_declared"]
    assert not report["connection_attempted"]
    assert not report["configuration_changed"]
    assert not report["runtime_verified"]
    assert main(["mcp-config-review", str(path)]) == 0
    output = capsys.readouterr().out
    assert "private-value" not in output
    assert json.loads(output) == report
    assert path.read_text() == content


@pytest.mark.parametrize("content", [
    '{"mcpServers":{},"mcpServers":{}}',
    '{"mcpServers":{},"mcp_servers":{}}',
    '{"mcpServers":{"burp":{"command":[]}}}',
    '{"mcpServers":{"burp":{},"BurpSuite":{}}}',
])
def test_ambiguous_or_invalid_config(tmp_path, content):
    path = tmp_path / "config.json"
    path.write_text(content)
    with pytest.raises(ValueError):
        inspect_config(path)


def test_missing_burp_is_not_runtime_failure(tmp_path):
    path = tmp_path / "config.json"
    path.write_text('{"mcpServers":{}}')
    assert inspect_config(path)["transport_shape"] == "absent"


def test_multiple_transports_not_resolved(tmp_path):
    path = tmp_path / "config.json"
    path.write_text('{"mcpServers":{"burp":{"url":"https://example.invalid","command":"synthetic"}}}')
    assert inspect_config(path)["transport_shape"] == "ambiguous"
