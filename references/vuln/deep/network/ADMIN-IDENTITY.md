---
id: zs.ref.vuln.deep.network.admin-identity
name: network-admin-identity-assurance
version: 0.1.0
canonical_source: true
domain: network
depth_target: 4
review_status: pending-independent-review
---

# Network administrator identity and privilege separation

Source-informed defensive study draft. Level 4 is a target under `zs.ref.standards.playbook`, not an independently awarded rating. The case is fictional, not a reported incident. Parent reference: `zs.ref.vuln.network`.

## Overview

Individual authentication and privilege decisions establish accountability for network changes. Emergency access and centrally managed accounts have different lifecycle requirements, and a shared account may obscure attribution. This study addresses control assurance and evidence interpretation, not exploitation.
## Security Model

The owner defines the protected resource and the allowed policy for network administrator identity and privilege separation. The security decision belongs to the component responsible for the relevant boundary; mere presence of a configuration option does not establish enforcement. Central identity services and local break-glass accounts require separate control and review.
## Technical Background

Individual authentication and privilege decisions establish accountability for network changes. Emergency access and centrally managed accounts have different lifecycle requirements, and a shared account may obscure attribution.

Central identity services and local break-glass accounts require separate control and review.

Network infrastructure separates transit forwarding, local control, and administration. Each plane has different availability and trust requirements; a policy that governs transit traffic may not govern traffic delivered to the device itself. Virtual and physical devices, cloud networks and routed enterprise networks implement these decisions through different mechanisms. Effective configuration, topology, ownership and software release determine whether a control is applicable. A port or service name alone does not prove vulnerability or exposure. Do not infer public reachability from a local diagram, and distinguish encryption from identity authentication and authorization. Use owner-approved configuration exports, policy simulations, logs with synthetic addresses, and documented equipment versions. The examples here deliberately omit packet-generation techniques, scanning procedures and operational exploitation. Historical RFCs describe architectural requirements and are not blanket approval of legacy algorithms; check the current protocol and vendor documentation before applying them.
## Classification

RFC 3871 section 2.12. This is a control/risk-specific reference; it does not create a new canonical vulnerability class. Use the existing taxonomy only when the actual root cause is supported. Distinguish a configuration gap, a demonstrated weakness and a confirmed impact.

**Indication:** A supplied access configuration contains an unapproved shared privilege assignment.
## Root Cause

Administrative identity or privileges do not match the approved role policy. Establish which component owns the decision and whether its effective release configuration actually differs from the approved design. Central identity services and local break-glass accounts require separate control and review.
## Preconditions

P04 is read-only: review authorized owner-provided material, a pinned version and documented policy. P06 requires separately authorized activity under the canonical rules; this study does not authorize any active operation. All examples and regressions use offline artificial records or local mocked components; do not contact targets or use real secrets.
## Security Controls

| Control owner | Expected control | Evidence or local assertion |
|---|---|---|
| Product or system owner | Define the approved policy and exceptions | Versioned policy and designated owner |
| Implementation owner | Enforce the mechanism-specific requirement | Prefer individual accounts, least privilege, managed emergency access and periodic review. |
| Release owner | Verify the actual configuration and version | Pinned release and effective settings |
| Evidence owner | Preserve a redacted and attributable record | Role matrix, identity lifecycle policy and local authorization records. |
| Regression owner | Retain expected normal functionality and denial behavior | An offline policy test permits a synthetic reader to view status but not modify configuration. |

A control may be compensating rather than primary. Explain its coverage, its operational limits, and any approved exception before judging effectiveness.
## Evidence Requirements

Role matrix, identity lifecycle policy and local authorization records. Record the intended decision, observed result, version, configuration context, and limitations. Keep policy records separate from observations and do not promote a missing artifact into positive evidence of a flaw.
Apply the canonical evidence-interpretation rules in `zs.ref.controls.evidence`. A blocked, identical or inconclusive observation alone does not prove a hypothesis false or a system secure.

## False Positive

A development-only or inapplicable configuration may be mistaken for the effective release policy. An owner-approved exception, if applicable and properly documented, may explain a difference. Confirm the actual component and the scope of the policy before classifying the discrepancy.
## False Negative

One synthetic success cannot cover all implementation variants. Central identity services and local break-glass accounts require separate control and review. Treat unreviewed components and deployment settings as unresolved rather than safe.
## Impact Analysis

Assess consequences only against the relevant protected resource and the owner-defined policy. A supplied access configuration contains an unapproved shared privilege assignment. If the supporting evidence establishes only a control gap, report that gap with its uncertainty rather than claiming unauthorized access, compromise or operational harm.
## Lab Case Studies

A fictional network console distinguishes read-only operations from configuration changes. This fictional case illustrates the control contract and is not a reproduction of a real incident. An offline policy test permits a synthetic reader to view status but not modify configuration. Record the intended policy and observed fixture result separately; classify any unresolved deployment applicability as insufficient evidence.
## Remediation

Prefer individual accounts, least privilege, managed emergency access and periodic review. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy.
## Regression Testing

An offline policy test permits a synthetic reader to view status but not modify configuration. Preserve the expected allowed case as well as the denied case. Verify the corrected local control using artificial records only; do not perform network probes, run unknown artifacts or change a production device.
## References

- Primary expert-maintained reference: RFC 3871 section 2.12 — https://datatracker.ietf.org/doc/html/rfc3871 (accessed 2026-12-12; verify applicable edition/revision at review).
- Parent domain: `zs.ref.vuln.network`.
- Review record: independent reviewer not assigned; claim-to-provision review and real incident study pending. No source's authors have reviewed this new synthesis.
