---
id: zs.phase.bug-bounty
name: bug-bounty-workflows
version: 0.1.0
canonical_source: true
phase: P09
description: >
  Canonical bug bounty workflow methodology. Governs program triage, scope matching,
  duplicate review, and submission readiness without auto-submitting or rewriting P10.
---

# Phase P09 — Bug Bounty Workflows

## 1. Objective

Decide whether a P06-validated finding should be submitted to a bug bounty program and
prepare the eligibility record for P10. This phase does not write the final report prose.

## 2. Entry conditions

- A finding passed P06 (`zs.schema.validation` with status `passed`).
- Program scope, exclusions, and disclosure terms are captured.
- `zs.rules.submission-gate` and `zs.rules.evidence` are loaded.

## 3. Non-negotiable rules

- **In scope on the day of submission.** Program scope changes; re-check before packing.
- **No out-of-scope or excluded classes.** Respect explicit exclusions even when a bug
  exists.
- **Check duplicates honestly.** Do not split one root cause into multiple submissions to
  inflate count.
- **Evidence redacted.** Verify `zs.rules.evidence` before any artifact leaves local disk.
- **Argue severity with facts.** Tie claims to demonstrated impact per `zs.core`, never
  adjectives.
- **No auto-submit.** A human reviews the submission gate before anything is sent.

## 4. Program triage

Follow `zs.ref.bounty.triage`:

- Verify asset inclusion, exclusions, safe-harbor terms, and testing constraints.
- Confirm whether staging/QA and production have different rules.
- Record the exact program version or snapshot in `scope_ref`.

## 5. Procedure

The orchestration is `zs.workflow.bounty` (`workflows/bounty.yaml`):

```
B01 program intake -> B02 scope match -> B03 duplicate check
    -> B04 submission gate -> B05 handoff to P10
```

If any step fails, mark the submission `withdrawn` or `rejected` with a reason; do not
force an ineligible finding through.

## 6. Duplicate discipline

Follow `zs.ref.bounty.duplicate`:

- Compare root cause, affected endpoint/component, and boundary crossed.
- Merge findings that share one root cause into one report or cross-reference chains
  explicitly.
- Do not submit a variant of an already-known issue unless it crosses a materially new
  boundary.

## 7. Output contract

- Follows `zs.schema.submission` and `templates/submission.md`.
- Required per submission: `id`, `finding_ref`, `program`, `scope_ref`,
  `duplicate_check_ref`, `status`, `severity_claim`, `evidence_ref`, `next_action`.
- `ready` and `submitted` require `severity_argument_ref`.
- `submitted` requires `submitted_ref`; `rejected` requires a reason in `notes`.
- Handoff to P10 produces the final report text.

## 8. Stop conditions

Withdraw or hold the submission if:

- The asset or vulnerability class was excluded.
- Evidence still contains secrets or third-party personal data.
- The finding is a duplicate or shares an already-submitted root cause.
- The impact claim exceeds what P06 actually demonstrated.
