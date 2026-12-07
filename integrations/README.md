# Integrations

Optional adapters to external and internal security tooling. No external scanner or executable tool adapter is wired in yet. The local invocation policy is implemented, but it does not execute processes.

## Contract

An integration adapter may:

- normalize input for a canonical workflow step,
- invoke a tool that the operator installed and authorized,
- normalize tool output into a candidate finding.

It may not:

- define scope, severity, or validation rules,
- decide whether a candidate is a finding,
- replace `zs.core` or any canonical rule.

## Registry

`tools.yaml` lists reserved tool slots with `contract-only` status. A contract-only slot
has no executable adapter and must not be described as available. `policy.py` rejects
unimplemented tools and checks target binding, scope, technique authorization, approval,
expiry, and request budgets. It only returns a decision; it never executes a process.

## Language allocation

- Python: future programmatic adapters.
- TypeScript: host-side glue (see `.opencode/zero-scout.ts`).
- Go: reserved for future high-performance, concurrent scanners and standalone binaries.
  No Go source exists in this iteration.

## Local review integration

The optional `zero_scout.mcp_server` exposes fixed local record-validation, CVSS and report-preparation functions over stdio. See `docs/LOCAL-MCP.md`. It does not activate the contract-only external tool slots or execute third-party tools.

The optional local Bandit adapter (`zero_scout.static_review`) accepts only operator-selected Python files in an authorized local directory. It is separate from the external tool registry and does not activate any live scanning slot. Results require human review.
