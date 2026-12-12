---
id: zs.ref.vuln.deep.network.route-policy
name: network-route-policy-assurance
version: 0.1.0
canonical_source: true
domain: network
depth_target: 4
review_status: pending-independent-review
case_evidence_status: documented-public-record
case_record: "Cloudflare-BGP-2019-06-24"
case_relation: direct
case_source: "https://blog.cloudflare.com/how-verizon-and-a-bgp-optimizer-knocked-large-parts-of-the-internet-offline-today/"
---

# Routing announcement policy integrity

Source-informed defensive study with a documented public case. Level 4 is a target under `zs.ref.standards.playbook`, not an independently awarded rating. Parent reference: `zs.ref.vuln.network`.

## Overview

Routing exchanges communicate reachability, but a received routing announcement is not proof that the announcing party is entitled to originate that reachability. Import and export policy express the operator's trust contract. This study addresses control assurance and evidence interpretation, not exploitation.
## Security Model

The owner defines the protected resource and the allowed policy for routing announcement policy integrity. The security decision belongs to the component responsible for the relevant boundary; mere presence of a configuration option does not establish enforcement. Internal routing and inter-domain peering have different relationship and authorization models.
## Technical Background

Routing exchanges communicate reachability, but a received routing announcement is not proof that the announcing party is entitled to originate that reachability. Import and export policy express the operator's trust contract.

Internal routing and inter-domain peering have different relationship and authorization models.

Network infrastructure separates transit forwarding, local control, and administration. Each plane has different availability and trust requirements; a policy that governs transit traffic may not govern traffic delivered to the device itself. Virtual and physical devices, cloud networks and routed enterprise networks implement these decisions through different mechanisms. Effective configuration, topology, ownership and software release determine whether a control is applicable. A port or service name alone does not prove vulnerability or exposure. Do not infer public reachability from a local diagram, and distinguish encryption from identity authentication and authorization. Use owner-approved configuration exports, policy simulations, logs with synthetic addresses, and documented equipment versions. The examples here deliberately omit packet-generation techniques, scanning procedures and operational exploitation. Historical RFCs describe architectural requirements and are not blanket approval of legacy algorithms; check the current protocol and vendor documentation before applying them.
## Classification

RFC 3871 section 2.7.5. This is a control/risk-specific reference; it does not create a new canonical vulnerability class. Use the existing taxonomy only when the actual root cause is supported. Distinguish a configuration gap, a demonstrated weakness and a confirmed impact.

**Indication:** A supplied offline routing-policy review finds an unmatched permitted announcement.
## Root Cause

Routing policy does not enforce approved reachability or export boundaries. Establish which component owns the decision and whether its effective release configuration actually differs from the approved design. Internal routing and inter-domain peering have different relationship and authorization models.
## Preconditions

P04 is read-only: review authorized owner-provided material, a pinned version and documented policy. P06 requires separately authorized activity under the canonical rules; this study does not authorize any active operation. All examples and regressions use offline artificial records or local mocked components; do not contact targets or use real secrets.
## Security Controls

| Control owner | Expected control | Evidence or local assertion |
|---|---|---|
| Product or system owner | Define the approved policy and exceptions | Versioned policy and designated owner |
| Implementation owner | Enforce the mechanism-specific requirement | Maintain explicit routing policies, appropriate validation mechanisms and approved changes. |
| Release owner | Verify the actual configuration and version | Pinned release and effective settings |
| Evidence owner | Preserve a redacted and attributable record | Authorized topology, peering contract and offline policy assertions with redacted approved prefixes. |
| Regression owner | Retain expected normal functionality and denial behavior | Publisher advisory, documented correction and approved regression results if available |

A control may be compensating rather than primary. Explain its coverage, its operational limits, and any approved exception before judging effectiveness.
## Evidence Requirements

Authorized topology, peering contract and offline policy assertions with redacted approved prefixes. Record the intended decision, observed result, version, configuration context, and limitations. Keep policy records separate from observations and do not promote a missing artifact into positive evidence of a flaw.
Apply the canonical evidence-interpretation rules in `zs.ref.controls.evidence`. A blocked, identical or inconclusive observation alone does not prove a hypothesis false or a system secure.

## False Positive

A development-only or inapplicable configuration may be mistaken for the effective release policy. An owner-approved exception, if applicable and properly documented, may explain a difference. Confirm the actual component and the scope of the policy before classifying the discrepancy.
## False Negative

One synthetic success cannot cover all implementation variants. Internal routing and inter-domain peering have different relationship and authorization models. Treat unreviewed components and deployment settings as unresolved rather than safe.
## Impact Analysis

Assess consequences only against the relevant protected resource and the owner-defined policy. A supplied offline routing-policy review finds an unmatched permitted announcement. If the supporting evidence establishes only a control gap, report that gap with its uncertainty rather than claiming unauthorized access, compromise or operational harm.
## Real-world Case Studies

### Cloudflare-BGP-2019-06-24

**Record type:** documented-incident. **Relation:** directly relevant documented weakness or control finding.

**Documented facts:** Cloudflare documented erroneous route propagation in June 2019 that disrupted Internet reachability.

**Evidence and limitations:** The cited record establishes the reported issue or event, not necessarily actual exploitation. Unless the source explicitly records an incident or assessment, none is asserted. No production logs, target validation or unpublished details were reviewed. Confirm affected and corrected releases from the publisher before drawing deployment conclusions.

**Root-cause and mitigation interpretation:** Maintain explicit routing policies, appropriate validation mechanisms and approved changes. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy. This is general control guidance, not a claim that the publisher implemented every measure.

**Case provenance:** Public authority or operator report; https://blog.cloudflare.com/how-verizon-and-a-bgp-optimizer-knocked-large-parts-of-the-internet-offline-today/. Reference catalog checked 2026-12-12.

## Remediation

Maintain explicit routing policies, appropriate validation mechanisms and approved changes. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy.
## Regression Testing

Review the publisher's affected and fixed release information and any documented correction or regression result. Where results are not published, mark them unavailable; do not invent observations. An authorized maintainer may verify the corrected control locally while preserving legitimate behavior. No live-target activity is authorized or execution results claimed here.

## References

- Documented case: Cloudflare-BGP-2019-06-24 — https://blog.cloudflare.com/how-verizon-and-a-bgp-optimizer-knocked-large-parts-of-the-internet-offline-today/
- Primary expert-maintained reference: RFC 3871 section 2.7.5 — https://datatracker.ietf.org/doc/html/rfc3871 (accessed 2026-12-12; verify applicable edition/revision at review).
- Parent domain: `zs.ref.vuln.network`.
- Review record: independent reviewer not assigned; public case provenance is recorded. Independent technical evaluation of the full playbook remains outstanding.
