---
id: zs.rules.cleanup-integrity
name: cleanup-integrity
version: 0.1.0
canonical_source: true
applies_to: [zs.core, zs.phase.cleanup-verification]
---

# Cleanup Integrity

## Rule

Cleanup restores tester-created state and proves it. It never hides activity or destroys
evidence.

## Allowed

- Removing test accounts, test files, and test configuration created for the engagement.
- Revoking access that was issued for the test.
- Removing local copies of test credentials and temporary artifacts.
- Recording the full list of actions and the verification result.
- Requesting owner confirmation and marking the record `verified` only after it is received.

## Never permitted

- Deleting, truncating, or editing logs on any system.
- Altering timestamps or file metadata to obscure activity.
- Deleting or modifying evidence collected for the finding.
- Touching data or configuration owned by other users.
- Making a system look untouched when it was in fact accessed.
- Marking a session `cleaned` without a verified `cleanup_ref`.

## Verification

- Name the verification method before starting.
- List each artifact removed and who confirmed it.
- Keep the record with the finding bundle so the client can audit cleanup.
- If verification fails, record `failed` with a reason and notify the owner.

## Sign-off

The cleanup owner or client contact confirms completion. The tester does not self-certify.
A record without a `verification_ref` cannot be `verified`.
