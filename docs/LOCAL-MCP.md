# Local MCP review server

Install the optional dependencies in a virtual environment:

```bash
python -m pip install -r scripts/requirements.txt -r scripts/requirements-extra.txt
PYTHONPATH=scripts python -m zero_scout.mcp_server
```

Configure a trusted host's local stdio MCP configuration with the Python executable,
arguments `-m zero_scout.mcp_server`, and an absolute PYTHONPATH pointing to this
checkout's scripts directory. Use the host's documented config format.

The optional server exposes exactly three local functions: validate_local_record,
cvss_score and prepare_review_report. It does not read arbitrary paths, run commands,
contact external systems, discover remote services, submit reports or install tools.
Use redacted data only; MCP host logs may retain inputs and outputs.

The external tool registry remains contract-only. This is a local server, not a
client for arbitrary third-party MCP servers. The SDK is restricted to the v1 API;
upgrade the code and tests before adopting a new major version.

Reference: https://github.com/modelcontextprotocol/python-sdk

The optional client can call the bundled server from the CLI: `PYTHONPATH=scripts python -m zero_scout mcp-local cvss_score arguments.yaml`, where arguments.yaml contains the vector field. It verifies the server's three-tool capability set and enforces a timeout. This is not a general-purpose remote MCP client.
