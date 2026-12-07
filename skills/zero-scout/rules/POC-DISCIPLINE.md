---
id: zs.rules.poc-discipline
name: poc-discipline
version: 0.1.0
canonical_source: true
applies_to: [zs.core, zs.phase.exploit-validation]
---

# PoC Discipline

## Rule

A PoC is the smallest authorized action that demonstrates a boundary crossing. It must be
repeatable by a reviewer without secrets, real user data, or destructive side effects.

## Required

- Clean preconditions recorded: test accounts, roles, session state, timestamp.
- Baseline observation before the changed input.
- Exactly one relevant variable changed per PoC.
- At least two successful reproductions from a clean state.
- Both attacker and victim identities owned by the tester when cross-user impact is claimed.
- Redacted evidence with timestamps per `zs.rules.evidence`.

## Not allowed

- Using real user records or credentials found during testing.
- Creating, modifying, or deleting production data unless explicitly authorized and isolated.
- Uploading files, executing commands, or causing availability impact.
- Reusing a token or cookie captured from another user.
- Relying on a modified local environment, debugger state, or tool artifact.
- Adding extra steps whose effect is not understood.

## Review standard

A reviewer must be able to:

1. Recreate the preconditions from the written steps.
2. Identify the single changed variable.
3. See the boundary crossing in the response or state.
4. Repeat the result independently.

If any item fails, the PoC is not sufficient and the validation is `failed`.
