---
id: zs.ref.validation.poc
name: poc-design
version: 0.1.0
canonical_source: true
---

# Minimal PoC Design

A PoC earns its place by being small, deterministic, and reviewable.

## Structure

1. **Preconditions** — target, authorization reference, test accounts and roles, timestamp.
2. **Baseline** — the normal response before any change.
3. **Change** — one variable: a parameter, an identity, or a context.
4. **Observation** — the response or state that differs.
5. **Reset** — return to a clean state.
6. **Repeat** — run steps 1-5 again and record the second result.

## One-variable discipline

| Change | Keep fixed |
|---|---|
| Object identifier | Account, session, headers |
| Account identity | Endpoint, parameters, session state |
| Authentication context | Target object and request body |
| Header or parameter | Everything else |

If two things change at once, the PoC does not show which one caused the boundary crossing.

## Determinism checks

- Same preconditions, same result on both runs.
- No reliance on timing races unless the race itself is the documented behavior under test.
- No dependency on a cached state that a reviewer cannot recreate.
- No dependence on a local proxy rule, modified client, or edited response.

## Common failure modes

- A baseline that already contains another user's data.
- A PoC that only works with a privileged test account.
- A result that disappears after the session is reset.
- An "impact" that is just an error message or version banner.
- Evidence captured before the change rather than after.

PoC rules are in `zs.rules.poc-discipline`; the validation gate is in `zs.rules.validation`.
