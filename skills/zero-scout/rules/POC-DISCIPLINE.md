---
id: zs.rules.poc-discipline
name: poc-discipline
version: 0.2.0
canonical_source: true
applies_to: [zs.core, zs.phase.exploit-validation]
---

# PoC Discipline

## Rule

A PoC is the smallest authorized action that demonstrates a boundary crossing. Its allowed
effects depend on a declared tier, not on a blanket ban on state change.

## Tiers

| Tier | Name | Allowed | Required authorization |
|---|---|---|---|
| 1 | `read-only` | Reads, comparisons, public metadata, inert markers | Standard written scope |
| 2 | `controlled-state` | Writes to dedicated test accounts or isolated test data: inert stored XSS marker, IDOR write between owned test accounts, CSRF with a test account, inert file upload | Written scope naming state-changing techniques and an `isolation_ref` |
| 3 | `high-impact` | Command-execution proof or executable upload on an explicitly isolated target | Separate written sign-off naming the technique, target, window, stop conditions, and `isolation_ref` |
| 4 | `prohibited` | Everything outside tiers 1-3 | Never permitted |

## Required for every tier

- Clean preconditions recorded: test accounts, roles, session state, timestamp.
- Baseline observation before the changed input.
- Exactly one relevant variable changed per PoC.
- At least two successful reproductions from a clean state.
- Both attacker and victim identities owned by the tester when cross-user impact is claimed.
- Redacted evidence with timestamps per `zs.rules.evidence`.

## Tier 2 constraints

- Use only test accounts and fixtures created for the engagement.
- Use inert payloads that prove the boundary without real user data.
- Verify the target is not shared with unrelated users before writing.
- Record `isolation_ref` naming the test account, fixture, or environment.

## Tier 3 constraints

- Prefer a lab replica or a target explicitly supplied for destructive testing.
- Never use production data or real user records.
- No persistence, no credential changes, no availability impact, no third-party systems.
- Record `isolation_ref` and stop at the first sign of unintended spread.
- Obtain separate written sign-off; program scope alone is insufficient.

## Tier 4 — never permitted

- Real user data, found credentials, or reused session tokens.
- Deleting, modifying, or creating records on shared production systems.
- Availability impact, denial of service, or load testing.
- Persistence, log tampering, or concealment.
- Any action outside the written scope or on a third party.

## Review standard

A reviewer must be able to recreate preconditions, identify the single changed variable,
see the boundary crossing, and repeat the result. An undeclared tier is treated as
`read-only`; a state-changing PoC must explicitly declare tier 2 or 3. Missing authorization
evidence for the declared tier makes validation `failed`.
