---
id: zs.phase.cleanup-verification
name: cleanup-and-evidence-integrity
version: 0.2.0
canonical_source: true
phase: P08
optional: true
description: >
  Optional cleanup governance for tester-created artifacts and test access.
  Verifies cleanup independently and preserves evidence integrity.
---

# Phase P08 — Cleanup and Evidence Integrity

## 1. Objective

Return the target to its agreed pre-test state only with respect to tester-created
artifacts and test access. Preserve all security evidence and disclose cleanup status
honestly. P08 is required when P07 or another authorized test action created artifacts
that must be removed; otherwise record not_applicable.

## 2. Explicit scope

This phase contains no log deletion, timestamp alteration, evidence destruction, or
concealment guidance. Cleanup is not an attempt to hide authorized activity.

## 3. Entry conditions

- A P07 session ended, or a separate authorized test action created a cleanup candidate.
- Ownership of each candidate is attributable to the tester.
- A cleanup owner, authorization reference, and verification method are named.

## 4. Non-negotiable rules

- Remove only artifacts created by the tester and explicitly covered by authorization.
- Preserve logs, timestamps, reports, and evidence.
- Never alter pre-existing data or configuration.
- Owner or independent evidence must verify completion; do not self-certify.
- Record every action and any residual risk.

## 5. Procedure

See workflows/cleanup.yaml:

C01 session intake -> C02 cleanup scope -> C03 authorized removal
-> C04 independent verification -> C05 owner sign-off and handoff

Do not mark a record verified without a verification_ref.

## 6. Allowed vs prohibited

Allowed: removing disposable test accounts or files created for the engagement, reverting
approved test configuration changes, revoking test-issued access, and recording outcomes.

Prohibited: deleting or editing server logs, changing timestamps, wiping evidence, modifying
records belonging to other users, or hiding activity from the owner.

## 7. Output contract

Follow zs.schema.cleanup-record and templates/cleanup-record.md. Status verified
requires completed_at and verification_ref. If there was nothing to clean, record
not_applicable rather than inventing a cleanup operation.

## 8. Stop conditions

Stop and report failed if ownership is uncertain, verification cannot be performed,
the owner declines sign-off, or evidence would need to be altered to complete cleanup.
