# Integrations

Optional adapters to external and internal security tooling. No tool is wired in yet.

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
has no executable adapter and must not be described as available.

## Language allocation

- Python: future programmatic adapters.
- TypeScript: host-side glue (see `.opencode/zero-scout.ts`).
- Go: reserved for future high-performance, concurrent scanners and standalone binaries.
  No Go source exists in this iteration.
