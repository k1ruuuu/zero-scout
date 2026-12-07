---
id: zs.phase.cleanup-verification
name: cleanup-and-evidence-integrity
version: 0.1.0
canonical_source: true
phase: P08
optional: true
description: >
  Optional cleanup governance. Removes tester-created artifacts, revokes test access,
  verifies the result with the owner, and preserves evidence integrity.
---

# Phase P08 — Cleanup & Evidence Integrity

## 1. Objective

Return the target to its pre-engagement state with respect to tester-created artifacts,
revoke any test access, and record verifiable owner acceptance. The finding evidence is
preserved and disclosed honestly.

## 2. Explicit scope of this document

The roadmap name "Covering Tracks" means **authorized cleanup** here. This phase contains
**no** log deletion, timestamp alteration, evidence destruction, or concealment guidance.
Adding anti-forensic technique content violates the phase contract.

## 3. Entry conditions

- P07 session is `ended`, or no continued access was used.
- `zs.rules.cleanup-integrity` and `zs.rules.evidence` are loaded.
- A cleanup owner and a verification method are named.

## 4. Non-negotiable rules

- **Remove only what the tester created.** Never touch pre-existing data or configuration.
- **Preserve evidence.** Do not delete logs, alter timestamps, or destroy records.
- **Disclose honestly.** The client receives a factual cleanup record.
- **Owner verifies.** The tester does not self-certify completion.
- **No concealment.** Cleanup is not an attempt to hide authorized activity.
- **Record everything.** Every removed artifact and every verification step is listed.

## 5. Procedure

The orchestration is `zs.workflow.cleanup` (`workflows/cleanup.yaml`):

```
C01 session intake -> C02 cleanup scope -> C03 artifact removal
    -> C04 verification -> C05 owner sign-off and handoff
```

Do not mark a record `verified` without an independent `verification_ref`.

## 6. Allowed vs prohibited

Allowed: removing test accounts and test files created for the engagement, reverting test
configuration changes, revoking test-issued access, deleting local copies of test secrets,
and recording the outcome.

Prohibited: deleting or editing server logs, changing timestamps, wiping evidence files,
modifying records belonging to other users, or hiding any activity from the owner.

## 7. Output contract

- Follows `zs.schema.cleanup-record` and `templates/cleanup-record.md`.
- Required per record: `id`, `session_ref`, `cleanup_owner`, `status`,
  `verification_method`, `next_action`.
- `generated_at` and `authorization_ref` are required at the top level.
- Status `verified` requires `completed_at` and `verification_ref`.
- The record's ID becomes the `cleanup_ref` used by P07 sessions.

## 8. Stop conditions

Stop and report `failed` if:

- Ownership of an artifact is uncertain.
- Verification cannot be performed.
- The owner declines sign-off.
- Any evidence would have to be altered to "complete" cleanup.
