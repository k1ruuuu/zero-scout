---
id: zs.ref.glossary
name: glossary
version: 0.1.0
canonical_source: true
---

# Glossary

Shared vocabulary for findings. Definitions describe the boundary crossed, not just the
acronym.

- **Asset** — An in-scope host, application, API, repository, device, or identity.
- **Boundary** — The security line being crossed: authentication, authorization, tenant
  isolation, data integrity, availability, or money.
- **Candidate** — An observed behavior that might be a vulnerability. Not yet validated.
- **Chain** — Two or more primitives that must be combined to demonstrate impact. Every
  link must be proven.
- **Confabulation** — A plausible but unobserved explanation produced by reasoning alone.
  Never a finding.
- **Cross-tenant access** — Reading or changing one organization's or user's data from
  another's authorized context.
- **Finding** — A candidate that passed the seven-question validation gate.
- **PoC** — The minimal set of requests or actions that reproduces the boundary crossing.
- **Scope** — Written description of authorized assets, time window, and techniques.
- **Surface** — The set of endpoints, parameters, roles, and interfaces available for test.

Specific vulnerability classes are intentionally not defined here. They belong in
phase-specific skills added under `skills/zero-scout/phases/`.
