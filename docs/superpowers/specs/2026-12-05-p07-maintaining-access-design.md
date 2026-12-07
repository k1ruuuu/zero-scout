# Zero-Scout P07 — Maintaining Access — Design Spec

- **Status:** approved (2026-12-05)
- **Type:** optional governance layer
- **Depends on:** P06 validation
- **Scope:** authorization governance, session record contract, deterministic validator, tests

## 1. Objective

Decide whether continued access after validation is authorized and necessary, and ensure it
is time-boxed, auditable, and cleaned up. P07 does not teach or implement persistence.

## 2. Safety boundaries (explicit)

This phase deliberately contains:

- **No** persistence techniques, payloads, backdoors, implants, web shells, credential
  creation, or startup modification instructions.
- **No** concealment, log tampering, or evidence deletion guidance.
- **No** executable tooling beyond a local record validator.

If a future contribution adds technique content, it violates this spec and must be rejected.

## 3. Decisions

- **Separate written authorization** is required for any post-validation access; program
  scope alone is insufficient.
- **Governance-first:** the core value is the decision gate, audit trail, and cleanup handoff.
- **P08 owns cleanup**; P07 records the obligation and the cleanup owner.
- Reuse `schema_tools.validate_collection` for validation; no new logic duplication.

## 4. Deliverables

| ID | File | Purpose |
|---|---|---|
| `zs.phase.maintaining-access` | `skills/zero-scout/phases/P07-maintaining-access.md` | Governance methodology |
| `zs.rules.post-exploitation-scope` | `skills/zero-scout/rules/POST-EXPLOITATION-SCOPE.md` | Authorization and prohibition rule |
| `zs.ref.postex.governance` | `references/postex/ACCESS-GOVERNANCE.md` | Roles, lifecycle, audit trail |
| `zs.workflow.maintaining-access` | `workflows/maintaining-access.yaml` | M01-M05 orchestration |
| `zs.schema.access-session` | `.agents/contracts/access-session-schema.yaml` | Session contract |
| — | `templates/access-session.md` | Session presentation shape |
| — | `integrations/contracts/access-tool.yaml` | Future tool adapter contract |
| — | `scripts/zero_scout/sessions.py` | Session validator |
| — | `tests/test_maintaining_access.py` | Coverage |

## 5. Validator behavior

`python3 -m zero_scout sessions <file>` checks top-level fields, per-session fields, enum
values, duplicate IDs, forbidden secret/technique fields, required time-box fields, that
`cleaned` sessions carry a `cleanup_ref`, and that `expires_at` is not before `started_at`
when both parse as timestamps. No target is contacted.

## 6. Verification

- Existing 103 tests remain green.
- New tests cover schema/template parity, workflow references, phase status, cleanup
  handoff, absence of technique content in canonical P07 files, CLI behavior, and that P08
  remains the cleanup owner.

## 7. Non-goals

- No persistence implementation, exploitation code, or operational tradecraft.
- No report submission workflow (P09) or report generation (P10).
