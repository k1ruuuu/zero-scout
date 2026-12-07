---
id: zs.rules.source-evidence
name: source-evidence
version: 0.1.0
canonical_source: true
applies_to: [zs.core, zs.phase.source-audit]
---

# Source Evidence

## Rule

A source lead is a claim about a pinned revision, not about a running system. Every claim
must be tied to a location and a path from an entry point.

## Required evidence

- `repo_ref` and `commit` at the inventory level.
- `path` and `line` for the suspicious code.
- `entry_point` that can be reached by an actor.
- `call_path` from that entry point to the suspicious sink.
- `evidence_ref` pointing to the local excerpt or note, with secrets redacted.
- `reachability` classification with a reason for `uncertain`, `dead-code`, or `test-only`.

## Reachability discipline

- Trace callers, not just callees.
- Check middleware, decorators, interceptors, and framework routing.
- Check feature flags, environment variables, and build tags.
- Treat generated and vendored code as separate from first-party code.
- If a gate cannot be resolved from source, mark `uncertain`; do not guess.

## Labels

- **lead** — pattern observed, reachability not yet confirmed.
- **verified** — reachability confirmed in source; runtime behavior still unproven.
- **killed** — dead, test-only, intended, or duplicate; reason recorded in `notes`.
- **promoted** — handed to P06 with a `validation_ref`.

## Redaction

Never copy a live secret, session token, private key, or personal record into a lead.
Mask the value and keep only the field name and location. If the secret appears live in
production, treat that as a separate finding candidate and follow `zs.rules.evidence`.

## Boundary with other phases

This rule governs source claims only. Runtime impact remains owned by
`zs.rules.validation`; class hypotheses remain owned by `zs.rules.hypothesis-discipline`.
A source lead never bypasses either.
