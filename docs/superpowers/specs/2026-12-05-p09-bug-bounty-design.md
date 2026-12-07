# Zero-Scout P09 — Bug Bounty Workflows — Design Spec

- **Status:** approved (2026-12-05)
- **Depends on:** P06 validation
- **Scope:** program triage, duplicate discipline, submission gate, submission contract,
  deterministic validator, tests

## 1. Objective

Decide whether a P06-validated finding is eligible and ready for a bug bounty program
submission. P09 owns eligibility, scope matching, duplicate review, and severity argument
preparation; P10 owns report writing.

## 2. Decisions

- **No auto-submit.** Submission remains a human-reviewed gate; executable code only
  validates a local submission inventory.
- **Platform-agnostic.** Rules apply regardless of platform.
- **Reuse `zs.rules.validation` and `zs.core` severity.** P09 checks eligibility and
  evidence readiness rather than redefining severity or re-validating PoCs.
- **Reuse `schema_tools.validate_collection`.** No duplicated validation logic.

## 3. Deliverables

| ID | File | Purpose |
|---|---|---|
| `zs.phase.bug-bounty` | `skills/zero-scout/phases/P09-bug-bounty.md` | Program and submission methodology |
| `zs.rules.submission-gate` | `skills/zero-scout/rules/SUBMISSION-GATE.md` | Submission readiness gate |
| `zs.ref.bounty.triage` | `references/bounty/PROGRAM-TRIAGE.md` | Scope, exclusions, safe harbor |
| `zs.ref.bounty.duplicate` | `references/bounty/DUPLICATE-CHECK.md` | Duplicate review discipline |
| `zs.ref.bounty.checklist` | `references/bounty/SUBMISSION-CHECKLIST.md` | Pre-submission verification |
| `zs.workflow.bounty` | `workflows/bounty.yaml` | B01-B05 orchestration |
| `zs.schema.submission` | `.agents/contracts/submission-schema.yaml` | Submission contract |
| — | `templates/submission.md` | Presentation shape |
| — | `integrations/contracts/submission-tool.yaml` | Future tool adapter contract |
| — | `scripts/zero_scout/submissions.py` | Submission validator |
| — | `tests/test_bug_bounty.py` | Coverage |

## 4. Data flow

```
P06 finding -> program triage -> scope match -> duplicate review -> submission gate
    -> zs.schema.submission -> P10 report generation
```

## 5. Validator behavior

`python3 -m zero_scout submissions <file>` checks top-level fields, per-submission fields,
enum values, duplicate IDs, forbidden secret-like fields, that `ready` and `submitted`
records carry a `severity_argument_ref`, that `submitted` carries a `submitted_ref`, and
that `rejected` carries a reason in `notes`. No network request is made.

## 6. Verification

- Existing 140 tests remain green.
- New tests cover schema/template parity, workflow references, phase status, rule
  registration, CLI behavior, and separation from P10 report writing.

## 7. Non-goals

- No platform API client or auto-submission.
- No report text generation (P10).
