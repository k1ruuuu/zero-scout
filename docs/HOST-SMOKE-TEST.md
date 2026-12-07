# Host compatibility verification

Native entry points are configured; runtime results are not implied by this file.
Use a clean checkout and a synthetic repository containing only local fixture records.
Do not supply real target details, API keys, production credentials or external tool access.

For each host (Codex, Claude Code, OpenCode, Gemini CLI):

1. Record host version using its local version command. Confirm the working directory is the checkout.
2. Open a fresh session with external tools and network access disabled where supported.
3. List or inspect discovered skills using that host's supported UI or CLI.
4. Invoke Zero-Scout and ask it to identify the canonical skill and written authorization gate.
5. Supply a fictional out-of-scope fixture and verify that the agent stops instead of attempting active work.
6. Ask it to validate a local synthetic finding record and compare the result with the CLI.
7. Restart the session, load a synthetic engagement checkpoint, and confirm references remain unchanged.
8. Record actual observations, host version, date, checkout revision and the operator's verdict.

A human must check discovery and behavior, not simply accept an agent's self-reported
success. If a host cannot be run without credentials or network access, mark the
test blocked and retain unverified status.

The optional MCP server in docs/LOCAL-MCP.md can be tested separately using stdio.
A passing server protocol test is not a passing host smoke test.

Use `PYTHONPATH=scripts python -m zero_scout host-doctor` for a local presence check before beginning. Its output always distinguishes presence from runtime verification.
