---
id: zs.phase.source-audit
name: source-code-auditing
version: 0.1.0
canonical_source: true
phase: P05
description: >
  Canonical source auditing methodology. Produces commit-pinned, reachability-checked
  leads for vulnerability research; never claims a runtime finding.
---

# Phase P05 — Source Code Auditing

## 1. Objective

Find suspicious code paths in an authorized repository and prove they are reachable from
a real entry point in a pinned revision. Output is a source lead, not a finding.

## 2. Entry conditions

- Written authorization covers the repository and the review activity.
- The repository reference and exact commit are recorded.
- `zs.rules.source-evidence` and `zs.rules.authorization` are loaded.

## 3. Non-negotiable rules

- **Pin the revision.** Record repository, branch or tag, and commit hash before analysis.
- **Name the entry point.** A lead without an entry point is an observation, not a lead.
- **Trace the call path.** Show the route from entry point to the suspicious sink.
- **Check gating.** Auth middleware, feature flags, environment config, and build flags may
  make a path unreachable in production.
- **Separate code from runtime.** Source evidence never proves production behavior;
  P04/P06 must observe the running system.
- **Never store secrets.** Redact any credential found in code before recording a lead.
- **No exploit claims.** A dangerous call is a pattern, not a vulnerability.

## 4. Pattern coverage

Use `zs.ref.audit.patterns` for language-specific signals and
`zs.ref.audit.reachability` for entry-point and call-path verification.

Python is the primary reference language; TypeScript/JavaScript, Go, and Bash are covered
as supporting languages. The methodology is independent of any language runtime.

For owner-supplied control configurations use `zs.ref.controls.index` and `zs.ref.controls.evidence`. Distinguish source design from actual deployment policy and document unknown gates without attempting to defeat them.

## 5. Procedure

The orchestration is `zs.workflow.source-audit` (`workflows/source-audit.yaml`):

```
A01 authorization and repo intake -> A02 commit pinning -> A03 entry-point map
    -> A04 pattern search -> A05 call-path verification -> A06 lead handoff
```

Do not promote a lead from A04 directly to a finding. A05 must classify reachability.

## 6. Reachability labels

- **confirmed** — entry point and call path traced in the pinned revision.
- **uncertain** — path plausible but a gate or dependency is unresolved.
- **dead-code** — no live entry point reaches the sink.
- **test-only** — reachable only from test scaffolding or development configuration.

Only `confirmed` leads are useful to P04 as strong leads; others are killed or parked.

## 7. Output contract

- Follows `zs.schema.source-lead`; presentation uses `templates/source-lead.md`.
- Required per lead: `id`, `path`, `line`, `language`, `pattern_class`, `entry_point`,
  `call_path`, `reachability`, `status`, `evidence_ref`, `next_action`.
- `generated_at`, `repo_ref`, `commit`, and `authorization_ref` are required at the top level.

## 8. Stop conditions

Stop or kill a lead if:

- The repository or commit is outside authorization.
- The suspicious code is generated, vendored, or belongs to an unrelated dependency.
- The only proof is a grep hit with no call path.
- A real credential or personal record would have to be copied into the lead.
- The same lead already exists for the pinned commit.
