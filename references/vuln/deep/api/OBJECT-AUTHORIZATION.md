---
id: zs.ref.vuln.deep.api.object-authorization
name: api-object-authorization-assurance
version: 0.1.0
canonical_source: true
domain: web
depth_target: 4
review_status: pending-independent-review
case_evidence_status: documented-public-record
case_record: "CVE-2021-36539"
case_relation: direct
case_source: "https://www.cve.org/CVERecord?id=CVE-2021-36539"
---

# Broken object-level authorization

Source-informed defensive study with a documented public case. Level 4 is a target under `zs.ref.standards.playbook`, not an independently awarded rating. Parent reference: `zs.ref.vuln.api`.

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
| Regression owner | Retain expected normal functionality and denial behavior | Publisher advisory, documented correction and approved regression results if available |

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
## Real-world Case Studies

### CVE-2021-36539

**Record type:** published-vulnerability. **Relation:** directly relevant documented weakness or control finding.

**Documented facts:** An educational application did not properly restrict file access by owner.

**Evidence and limitations:** The cited record establishes the reported issue or event, not necessarily actual exploitation. Unless the source explicitly records an incident or assessment, none is asserted. No production logs, target validation or unpublished details were reviewed. Confirm affected and corrected releases from the publisher before drawing deployment conclusions.

**Root-cause and mitigation interpretation:** Apply resource-level authorization in the service or data access layer and maintain consistent tenant constraints. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy. This is general control guidance, not a claim that the publisher implemented every measure.

**Case provenance:** MITRE CWE 5.0 Selected Observed Examples (catalog cross-reference); https://www.cve.org/CVERecord?id=CVE-2021-36539; https://cwe.mitre.org/data/definitions/639.html. Reference catalog checked 2026-12-12.

## Remediation

Apply resource-level authorization in the service or data access layer and maintain consistent tenant constraints. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy.
## Regression Testing

Review the publisher's affected and fixed release information and any documented correction or regression result. Where results are not published, mark them unavailable; do not invent observations. An authorized maintainer may verify the corrected control locally while preserving legitimate behavior. No live-target activity is authorized or execution results claimed here.

## References

- Documented case: CVE-2021-36539 — https://www.cve.org/CVERecord?id=CVE-2021-36539
- Case classification or supporting source: https://cwe.mitre.org/data/definitions/639.html
- Primary expert-maintained reference: API1:2023 — https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/ (accessed 2026-12-12; verify applicable edition/revision at review).
- Parent domain: `zs.ref.vuln.api`.
- Review record: independent reviewer not assigned; public case provenance is recorded. Independent technical evaluation of the full playbook remains outstanding.
