# Zero-Scout P08 — Cleanup & Evidence Integrity — Design Spec

- **Status:** approved (2026-12-05)
- **Type:** optional governance layer
- **Depends on:** P07 access sessions (when used)
- **Scope:** cleanup governance, verification record contract, deterministic validator, tests

## 1. Objective

Remove only artifacts the tester created, revoke test access, verify the result, and obtain
owner acceptance. Evidence of the finding stays intact and is disclosed honestly.

## 2. Safety boundaries (explicit)

The original roadmap name "Covering Tracks" is interpreted here as **authorized cleanup**.
This phase contains:

- **No** log deletion, timestamp alteration, evidence destruction, or concealment guidance.
- **No** anti-forensics techniques or tooling.
- **No** executable code beyond a local cleanup-record validator.

Any contribution adding concealment techniques violates this spec and must be rejected.

## 3. Decisions

- Cleanup is a **verification workflow**, not a cover-up.
- P08 produces a `cleanup_ref` that P07 sessions use to become `cleaned`.
- The owner signs off; the tester does not self-certify.
- Reuse `schema_tools.validate_collection`; no duplicated validation logic.

## 4. Deliverables

| ID | File | Purpose |
|---|---|---|
| `zs.phase.cleanup-verification` | `skills/zero-scout/phases/P08-cleanup-verification.md` | Cleanup methodology |
| `zs.rules.cleanup-integrity` | `skills/zero-scout/rules/CLEANUP-INTEGRITY.md` | Allowed vs prohibited actions |
| `zs.ref.cleanup.verification` | `references/cleanup/CLEANUP-VERIFICATION.md` | Verification and sign-off |
| `zs.workflow.cleanup` | `workflows/cleanup.yaml` | C01-C05 orchestration |
| `zs.schema.cleanup-record` | `.agents/contracts/cleanup-schema.yaml` | Record contract |
| — | `templates/cleanup-record.md` | Record presentation shape |
| — | `integrations/contracts/cleanup-tool.yaml` | Future tool adapter contract |
| — | `scripts/zero_scout/cleanups.py` | Record validator |
| — | `tests/test_cleanup_verification.py` | Coverage |

## 5. Validator behavior

`python3 -m zero_scout cleanups <file>` checks top-level fields, per-record fields, enum
values, duplicate IDs, forbidden secret/anti-forensic fields, that `verified` records carry
a `completed_at` and `verification_ref`, and that `failed` records carry a reason in `notes`.
No target is contacted.

## 6. Verification

- Existing 121 tests remain green.
- New tests cover schema/template parity, workflow references, phase status, P07 linkage,
  absence of anti-forensic content, CLI behavior, and owner sign-off requirements.

## 7. Non-goals

- No anti-forensics, log tampering, or evidence deletion.
- No reporting/submission workflow (P09/P10).
