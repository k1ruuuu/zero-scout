---
id: zs.ref.vuln.defensive-review
name: defensive-control-review
version: 0.1.0
canonical_source: true
---

# Defensive security control review

Use this reference for owned code, configuration, synthetic fixtures and expressly
authorized isolated test environments. It is a review checklist, not a probe catalog.
An absent control is a lead, not proof of exploitability. Document compensating
controls, intended behavior and remediation before assigning severity.

| Domain | Control to review | Evidence and remediation |
|---|---|---|
| Authentication | Identity lifecycle, MFA, recovery, token lifetime and revocation | Review design and owned unit tests; enforce short-lived sessions, revocation and consistent recovery policy |
| Access control | Default deny, object and function permissions, tenant isolation | Review role-policy matrices and negative tests using synthetic identities; enforce authorization at every service boundary |
| Business logic | Server-derived prices, entitlement state machine, idempotency | Review invariants and unit tests with fictional data; reject invalid state transitions |
| API, GraphQL, WebSocket | Schema validation, resolver and message permissions, resource budgets | Inspect API contracts and authorization tests; enforce per-operation policies, bounds and secure defaults |
| Cloud and infrastructure | IAM least privilege, public exposure, network segmentation, logging | Inspect owner-provided configuration exports; remove unnecessary grants and public access |
| Concurrency | Atomic state transitions, transaction isolation, idempotency | Review transaction boundaries and deterministic local concurrency tests; enforce invariants in storage |
| Cryptography | Established algorithms, key lifecycle, authenticated encryption | Review algorithms and key-management policies without recording keys; replace custom cryptography |
| Serialization | Typed decoding, allowlists, safe parsing | Inspect parser configuration and local regression tests; avoid executable object reconstruction |
| Supply chain | Dependency inventory, provenance, update policy, build isolation | Review manifests, lockfiles and SBOMs; verify signatures and track supported versions |
| Mobile and IoT | Secure storage, permissions, update integrity, trust boundaries | Review owned build configuration and device fixtures; enforce signed updates and least privilege |
| Privacy | Data minimization, retention, access auditing | Review data-flow diagrams and synthetic tests; redact all records and minimize retention |

## Review workflow

1. Record the authorized component, pinned revision and control objective.
2. Collect owner-provided design, configuration or local unit-test evidence.
3. Distinguish observed facts, assumptions and unknowns.
4. Record expected behavior, observed behavior and compensating controls.
5. Recommend a specific mitigation and a local negative regression test.
6. Require human review before classifying any finding as confirmed.
7. Do not expand scope based on a dependency, redirect, cloud account or third-party service.

## External standards

- OWASP ASVS 5.0: https://owasp.org/projects/asvs
- OWASP API Security: https://owasp.org/API-Security/
- OWASP MASVS: https://mas.owasp.org/MASVS/
- NIST SSDF: https://csrc.nist.gov/projects/ssdf
- FIRST CVSS: https://www.first.org/cvss/

These references complement the canonical Zero-Scout rules. They do not grant
authorization and are not a substitute for the original standard.
