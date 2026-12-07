---
id: zs.ref.cleanup.verification
name: cleanup-verification
version: 0.1.0
canonical_source: true
---

# Cleanup Verification

This reference covers proof of cleanup. It contains no concealment or anti-forensic guidance.

## Verification lifecycle

```
ended session -> cleanup scope -> artifact removal -> verification -> owner sign-off
```

## Scope inventory

For each item, record:

- What was created by the tester.
- Where it was created.
- Who owns it and who approved removal.
- The removal action and its timestamp.

Do not include items that existed before the engagement.

## Verification methods

| Method | Use when |
|---|---|
| Owner checklist confirmation | Artifacts are visible to the owner |
| Read-back check | A test account or file should no longer exist |
| Access revocation confirmation | Test-issued access must be disabled |
| Configuration diff | Test-only configuration was reverted |

Pick the method before starting. Record the result and the verifier.

## Sign-off

- `verified` requires a `verification_ref` naming the confirmation.
- `failed` requires a reason in `notes` and immediate owner notification.
- The cleanup record ID is returned to P07 as `cleanup_ref`.

## Evidence integrity

- Keep all finding evidence unchanged.
- Do not delete or edit logs to make activity disappear.
- Disclose that testing occurred wherever the engagement requires it.
