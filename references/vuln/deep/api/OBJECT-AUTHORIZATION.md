---
id: zs.ref.vuln.deep.api.object-authorization
name: api-object-authorization-assurance
version: 0.1.0
canonical_source: true
domain: web
depth_target: 4
review_status: pending-independent-review
---

# Broken object-level authorization

Source-informed defensive study draft. Level 4 is a target under `zs.ref.standards.playbook`, not an independently awarded rating. The case is fictional, not a reported incident. Parent reference: `zs.ref.vuln.api`.

## Overview

Object identity and caller identity are separate properties. The service must decide whether the authenticated principal is permitted to perform the requested operation on the resolved object, including its tenant association. This study addresses control assurance and evidence interpretation, not exploitation.
## Security Model

The owner defines the protected resource and the allowed policy for broken object-level authorization. The security decision belongs to the component responsible for the relevant boundary; mere presence of a configuration option does not establish enforcement. REST repositories and GraphQL resolvers have different access enforcement locations.
## Technical Background

Object identity and caller identity are separate properties. The service must decide whether the authenticated principal is permitted to perform the requested operation on the resolved object, including its tenant association.

REST repositories and GraphQL resolvers have different access enforcement locations.

An API exposes a contract to one or more clients, but the server owns resource access and business-state decisions. API gateways may enforce coarse rules while downstream services enforce object and field policy; neither substitutes for the other. REST, GraphQL, asynchronous operations and service-to-service contracts have different data models and error semantics. A review should identify the policy owner, documented caller identity, allowed operations and relevant data class. A successful request is not proof that a forbidden decision was made, and an error does not establish the absence of a flaw. Compare owner-supplied contract records and synthetic fixtures for the exact version. API risk categories describe families of failures, not necessarily individual software weaknesses; a reviewer must narrow classification when evidence supports it. Do not use production accounts, external requests or actual customer records in the cases described here.
## Classification

API1:2023. This is a control/risk-specific reference; it does not create a new canonical vulnerability class. Use the existing taxonomy only when the actual root cause is supported. Distinguish a configuration gap, a demonstrated weakness and a confirmed impact.

**Indication:** A supplied access-decision record contradicts the owner-defined object policy.
## Root Cause

The resolved object's ownership or policy is not checked at the protected operation. Establish which component owns the decision and whether its effective release configuration actually differs from the approved design. REST repositories and GraphQL resolvers have different access enforcement locations.
## Preconditions

P04 is read-only: review authorized owner-provided material, a pinned version and documented policy. P06 requires separately authorized activity under the canonical rules; this study does not authorize any active operation. All examples and regressions use offline artificial records or local mocked components; do not contact targets or use real secrets.
## Security Controls

| Control owner | Expected control | Evidence or local assertion |
|---|---|---|
| Product or system owner | Define the approved policy and exceptions | Versioned policy and designated owner |
| Implementation owner | Enforce the mechanism-specific requirement | Apply resource-level authorization in the service or data access layer and maintain consistent tenant constraints. |
| Release owner | Verify the actual configuration and version | Pinned release and effective settings |
| Evidence owner | Preserve a redacted and attributable record | Synthetic ownership matrix, service policy and local decision results for allowed and denied objects. |
| Regression owner | Retain expected normal functionality and denial behavior | A local policy unit test accepts an entitled identity and rejects another artificial identity. |

A control may be compensating rather than primary. Explain its coverage, its operational limits, and any approved exception before judging effectiveness.
## Evidence Requirements

Synthetic ownership matrix, service policy and local decision results for allowed and denied objects. Record the intended decision, observed result, version, configuration context, and limitations. Keep policy records separate from observations and do not promote a missing artifact into positive evidence of a flaw.
Apply the canonical evidence-interpretation rules in `zs.ref.controls.evidence`. A blocked, identical or inconclusive observation alone does not prove a hypothesis false or a system secure.

## False Positive

A development-only or inapplicable configuration may be mistaken for the effective release policy. An owner-approved exception, if applicable and properly documented, may explain a difference. Confirm the actual component and the scope of the policy before classifying the discrepancy.
## False Negative

One synthetic success cannot cover all implementation variants. REST repositories and GraphQL resolvers have different access enforcement locations. Treat unreviewed components and deployment settings as unresolved rather than safe.
## Impact Analysis

Assess consequences only against the relevant protected resource and the owner-defined policy. A supplied access-decision record contradicts the owner-defined object policy. If the supporting evidence establishes only a control gap, report that gap with its uncertainty rather than claiming unauthorized access, compromise or operational harm.
## Lab Case Studies

A fictional invoice model restricts each invoice to its assigned tenant. This fictional case illustrates the control contract and is not a reproduction of a real incident. A local policy unit test accepts an entitled identity and rejects another artificial identity. Record the intended policy and observed fixture result separately; classify any unresolved deployment applicability as insufficient evidence.
## Remediation

Apply resource-level authorization in the service or data access layer and maintain consistent tenant constraints. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy.
## Regression Testing

A local policy unit test accepts an entitled identity and rejects another artificial identity. Preserve the expected allowed case as well as the denied case. Verify the corrected local control using artificial records only; do not perform network probes, run unknown artifacts or change a production device.
## References

- Primary expert-maintained reference: API1:2023 — https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/ (accessed 2026-12-12; verify applicable edition/revision at review).
- Parent domain: `zs.ref.vuln.api`.
- Review record: independent reviewer not assigned; claim-to-provision review and real incident study pending. No source's authors have reviewed this new synthesis.
