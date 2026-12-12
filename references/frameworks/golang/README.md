---
id: zs.ref.framework.golang
name: golang-context
version: 0.1.0
canonical_source: true
---

# Go Context

Load with `references/audit/PATTERNS.md`.

- Template escaping, command construction and path confinement.
- Context cancellation and timeout behavior affect availability claims.

## Control ownership

Go HTTP routing and middleware establish request context, but authorization belongs at each protected operation. Preserve context cancellation through data access, define request body bounds and appropriate server/client timeouts. Explicitly document which trusted upstreams may supply identity or proxy metadata.

## Secure implementation

Use html/template contextual escaping for HTML output; text/template has different semantics. Use parameter binding for data access, fixed process execution interfaces instead of shell strings, and filesystem confinement with symlink-aware policy where required. Validate decoded structure and explicitly map permitted fields. Treat goroutine safety and transaction consistency as independent concerns.

## Evidence and regression

Use pinned Go and module versions, table-driven local tests and synthetic identities. Verify policy decisions, valid and invalid input handling, resource bounds and deterministic transaction invariants. The race detector can identify data races during tests but does not prove all business-level concurrency invariants.

## Reference

[Go security resources](https://go.dev/security/).
