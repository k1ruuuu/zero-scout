---
id: zs.ref.validation.poc
name: poc-design
version: 0.1.0
canonical_source: true
---

# Minimal PoC Design

A PoC earns its place by being small, deterministic, reviewable, and correctly tiered.

## Structure

1. **Preconditions** — target, authorization reference, poc tier, test accounts and roles, timestamp.
2. **Baseline** — the normal response before any change.
3. **Change** — one variable: a parameter, an identity, or a context.
4. **Observation** — the response or state that differs.
5. **Reset** — return to a clean state.
6. **Repeat** — run steps 1-5 again and record the second result.

## Choosing a tier

| Need | Tier |
|---|---|
| Reflect XSS, IDOR read, version exposure, header reflection | `read-only` |
| Stored XSS marker, IDOR write, CSRF state change, inert upload | `controlled-state` |
| Command-execution proof or executable upload | `high-impact` |
| Real user data, shared production writes, availability impact | `prohibited` |

A higher tier requires more evidence, not less. Never downgrade the tier after observing
that a lower tier cannot demonstrate the boundary.

## One-variable discipline

| Change | Keep fixed |
|---|---|
| Object identifier | Account, session, headers |
| Account identity | Endpoint, parameters, session state |
| Authentication context | Target object and request body |
| Header or parameter | Everything else |

## Determinism checks

- Same preconditions, same result on both runs.
- No reliance on timing races unless the race is the documented behavior under test.
- No dependency on cached state a reviewer cannot recreate.
- No dependence on a local proxy rule, modified client, or edited response.

## Common failure modes

- A baseline that already contains another user's data.
- A PoC that only works with a privileged test account.
- A result that disappears after the session is reset.
- A state-changing PoC with no `isolation_ref`.
- An "impact" that is just an error message or version banner.

Tier rules live in `zs.rules.poc-discipline`; the validation gate is in `zs.rules.validation`.
