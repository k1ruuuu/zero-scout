---
id: zs.ref.vuln.deep.api.property-authorization
name: api-property-authorization-assurance
version: 0.1.0
canonical_source: true
domain: web
depth_target: 4
review_status: pending-independent-review
---

# Broken object property-level authorization

Source-informed defensive study draft. Level 4 is a target under `zs.ref.standards.playbook`, not an independently awarded rating. The case is fictional, not a reported incident. Parent reference: `zs.ref.vuln.api`.

## Overview

An authorized object can contain fields subject to different disclosure or mutation rules. Serialization and update binding need field-level policy independent of the ability to access the object itself. This study addresses control assurance and evidence interpretation, not exploitation.
## Security Model

The owner defines the protected resource and the allowed policy for broken object property-level authorization. The security decision belongs to the component responsible for the relevant boundary; mere presence of a configuration option does not establish enforcement. DTO-based REST responses, GraphQL field resolvers and bulk update models have different field boundaries.
## Technical Background

An authorized object can contain fields subject to different disclosure or mutation rules. Serialization and update binding need field-level policy independent of the ability to access the object itself.

DTO-based REST responses, GraphQL field resolvers and bulk update models have different field boundaries.

An API exposes a contract to one or more clients, but the server owns resource access and business-state decisions. API gateways may enforce coarse rules while downstream services enforce object and field policy; neither substitutes for the other. REST, GraphQL, asynchronous operations and service-to-service contracts have different data models and error semantics. A review should identify the policy owner, documented caller identity, allowed operations and relevant data class. A successful request is not proof that a forbidden decision was made, and an error does not establish the absence of a flaw. Compare owner-supplied contract records and synthetic fixtures for the exact version. API risk categories describe families of failures, not necessarily individual software weaknesses; a reviewer must narrow classification when evidence supports it. Do not use production accounts, external requests or actual customer records in the cases described here.
## Classification

API3:2023. This is a control/risk-specific reference; it does not create a new canonical vulnerability class. Use the existing taxonomy only when the actual root cause is supported. Distinguish a configuration gap, a demonstrated weakness and a confirmed impact.

**Indication:** A synthetic response or update-decision record contains a field outside its documented policy.
## Root Cause

Response selection or update binding is broader than the role-specific field contract. Establish which component owns the decision and whether its effective release configuration actually differs from the approved design. DTO-based REST responses, GraphQL field resolvers and bulk update models have different field boundaries.
## Preconditions

P04 is read-only: review authorized owner-provided material, a pinned version and documented policy. P06 requires separately authorized activity under the canonical rules; this study does not authorize any active operation. All examples and regressions use offline artificial records or local mocked components; do not contact targets or use real secrets.
## Security Controls

| Control owner | Expected control | Evidence or local assertion |
|---|---|---|
| Product or system owner | Define the approved policy and exceptions | Versioned policy and designated owner |
| Implementation owner | Enforce the mechanism-specific requirement | Define explicit readable and writable field sets, enforce permissions in the service and review schema changes. |
| Release owner | Verify the actual configuration and version | Pinned release and effective settings |
| Evidence owner | Preserve a redacted and attributable record | Role-field matrix, response schema, update schema and local assertions using artificial values. |
| Regression owner | Retain expected normal functionality and denial behavior | A local contract test preserves approved fields and rejects or omits restricted ones. |

A control may be compensating rather than primary. Explain its coverage, its operational limits, and any approved exception before judging effectiveness.
## Evidence Requirements

Role-field matrix, response schema, update schema and local assertions using artificial values. Record the intended decision, observed result, version, configuration context, and limitations. Keep policy records separate from observations and do not promote a missing artifact into positive evidence of a flaw.
Apply the canonical evidence-interpretation rules in `zs.ref.controls.evidence`. A blocked, identical or inconclusive observation alone does not prove a hypothesis false or a system secure.

## False Positive

A development-only or inapplicable configuration may be mistaken for the effective release policy. An owner-approved exception, if applicable and properly documented, may explain a difference. Confirm the actual component and the scope of the policy before classifying the discrepancy.
## False Negative

One synthetic success cannot cover all implementation variants. DTO-based REST responses, GraphQL field resolvers and bulk update models have different field boundaries. Treat unreviewed components and deployment settings as unresolved rather than safe.
## Impact Analysis

Assess consequences only against the relevant protected resource and the owner-defined policy. A synthetic response or update-decision record contains a field outside its documented policy. If the supporting evidence establishes only a control gap, report that gap with its uncertainty rather than claiming unauthorized access, compromise or operational harm.
## Lab Case Studies

A fictional staff directory exposes public names but restricts payroll fields. This fictional case illustrates the control contract and is not a reproduction of a real incident. A local contract test preserves approved fields and rejects or omits restricted ones. Record the intended policy and observed fixture result separately; classify any unresolved deployment applicability as insufficient evidence.
## Remediation

Define explicit readable and writable field sets, enforce permissions in the service and review schema changes. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy.
## Regression Testing

A local contract test preserves approved fields and rejects or omits restricted ones. Preserve the expected allowed case as well as the denied case. Verify the corrected local control using artificial records only; do not perform network probes, run unknown artifacts or change a production device.
## References

- Primary expert-maintained reference: API3:2023 — https://api-security.owasp.org/editions/2023/en/0xa3-broken-object-property-level-authorization/ (accessed 2026-12-12; verify applicable edition/revision at review).
- Parent domain: `zs.ref.vuln.api`.
- Review record: independent reviewer not assigned; claim-to-provision review and real incident study pending. No source's authors have reviewed this new synthesis.
