---
id: zs.ref.foundations.trust
name: trust-model
version: 0.1.0
canonical_source: true
---

# Trust Model

A trust model says who may influence what. Weaknesses arise when data crosses a trust
boundary without the check that the model promises.

## Components

- **Principals** — users, roles, services, devices, tenants, external callers.
- **Assets** — data, functions, identities, money, physical actuators.
- **Boundaries** — points where a principal's influence is supposed to be reduced.
- **Controls** — authentication, authorization, validation, isolation, signing, logging.
- **Assumptions** — what the design believes about its inputs and environment.

## Questions

1. Which principal controls the input at each boundary?
2. Which control is supposed to reduce that influence?
3. Is the control enforced at the boundary or assumed from an earlier step?
4. What happens when the control is misconfigured, bypassed, or absent?
5. Does an observed behavior prove the promise was broken?

Treat an assumption as unverified until P04 observation or an authorized source lead confirms it.
