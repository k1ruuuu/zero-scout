---
id: zs.ref.vuln.deep.mobile.data-minimization
name: mobile-data-minimization-assurance
version: 0.1.0
canonical_source: true
domain: mobile
depth_target: 4
review_status: pending-independent-review
case_evidence_status: documented-public-record
case_record: "FTC-InMarket-2024"
case_relation: direct
case_source: "https://www.ftc.gov/news-events/news/press-releases/2024/05/ftc-finalizes-order-inmarket-prohibiting-it-selling-or-sharing-precise-location-data"
---

# Mobile excessive data collection and permissions

Source-informed defensive study with a documented public case. Level 4 is a target under `zs.ref.standards.playbook`, not an independently awarded rating. Parent reference: `zs.ref.vuln.mobile`.

## Overview

Data minimization limits collection and access to information needed for a declared purpose. Platform permissions govern access to certain resources but do not by themselves establish legitimate collection or retention. This study addresses control assurance and evidence interpretation, not exploitation.
## Security Model

The owner defines the protected resource and the allowed policy for mobile excessive data collection and permissions. The security decision belongs to the component responsible for the relevant boundary; mere presence of a configuration option does not establish enforcement. Operating-system permission prompts, optional telemetry and backend collection have different enforcement points.
## Technical Background

Data minimization limits collection and access to information needed for a declared purpose. Platform permissions govern access to certain resources but do not by themselves establish legitimate collection or retention.

Operating-system permission prompts, optional telemetry and backend collection have different enforcement points.

A mobile application operates within a platform sandbox and interacts with operating-system services, other applications, remote APIs and local storage. Android and iOS expose different APIs and lifecycle behavior; the exact OS release and application configuration determine the available security guarantees. Server-side authorization remains necessary even when client-side protections work as designed. Local authentication may protect access to a device-held operation or credential without replacing remote identity policy. App distribution and debugging profiles can differ, so evidence should refer to an approved release build and its declared supported platform versions. Treat platform protections as layers, not proof that a device or backend is immune to compromise. Use supplied manifests, design records and synthetic app fixtures without modifying devices or bypassing their controls. Distinguish a weakness, missing defense-in-depth measure and an actual boundary violation.
## Classification

MASVS-PRIVACY-1. This is a control/risk-specific reference; it does not create a new canonical vulnerability class. Use the existing taxonomy only when the actual root cause is supported. Distinguish a configuration gap, a demonstrated weakness and a confirmed impact.

**Indication:** A supplied synthetic collection inventory includes an unnecessary field or permission.
## Root Cause

Data collection or permission requests exceed the documented purpose or access policy. Establish which component owns the decision and whether its effective release configuration actually differs from the approved design. Operating-system permission prompts, optional telemetry and backend collection have different enforcement points.
## Preconditions

P04 is read-only: review authorized owner-provided material, a pinned version and documented policy. P06 requires separately authorized activity under the canonical rules; this study does not authorize any active operation. All examples and regressions use offline artificial records or local mocked components; do not contact targets or use real secrets.
## Security Controls

| Control owner | Expected control | Evidence or local assertion |
|---|---|---|
| Product or system owner | Define the approved policy and exceptions | Versioned policy and designated owner |
| Implementation owner | Enforce the mechanism-specific requirement | Collect only required fields, request permissions in context, and implement appropriate retention and deletion. |
| Release owner | Verify the actual configuration and version | Pinned release and effective settings |
| Evidence owner | Preserve a redacted and attributable record | Feature purpose, declared data flows, permission policy and local collection-model results. |
| Regression owner | Retain expected normal functionality and denial behavior | Publisher advisory, documented correction and approved regression results if available |

A control may be compensating rather than primary. Explain its coverage, its operational limits, and any approved exception before judging effectiveness.
## Evidence Requirements

Feature purpose, declared data flows, permission policy and local collection-model results. Record the intended decision, observed result, version, configuration context, and limitations. Keep policy records separate from observations and do not promote a missing artifact into positive evidence of a flaw.
Apply the canonical evidence-interpretation rules in `zs.ref.controls.evidence`. A blocked, identical or inconclusive observation alone does not prove a hypothesis false or a system secure.

## False Positive

A development-only or inapplicable configuration may be mistaken for the effective release policy. An owner-approved exception, if applicable and properly documented, may explain a difference. Confirm the actual component and the scope of the policy before classifying the discrepancy.
## False Negative

One synthetic success cannot cover all implementation variants. Operating-system permission prompts, optional telemetry and backend collection have different enforcement points. Treat unreviewed components and deployment settings as unresolved rather than safe.
## Impact Analysis

Assess consequences only against the relevant protected resource and the owner-defined policy. A supplied synthetic collection inventory includes an unnecessary field or permission. If the supporting evidence establishes only a control gap, report that gap with its uncertainty rather than claiming unauthorized access, compromise or operational harm.
## Real-world Case Studies

### FTC-InMarket-2024

**Record type:** regulatory-case. **Relation:** directly relevant documented weakness or control finding.

**Documented facts:** The FTC finalized a May 2024 settlement over allegations of unlawful location-data collection and use, with requirements concerning consent, deletion and privacy governance.

**Evidence and limitations:** The cited record establishes the reported issue or event, not necessarily actual exploitation. Unless the source explicitly records an incident or assessment, none is asserted. No production logs, target validation or unpublished details were reviewed. Confirm affected and corrected releases from the publisher before drawing deployment conclusions.

**Root-cause and mitigation interpretation:** Collect only required fields, request permissions in context, and implement appropriate retention and deletion. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy. This is general control guidance, not a claim that the publisher implemented every measure.

**Case provenance:** Public authority or operator report; https://www.ftc.gov/news-events/news/press-releases/2024/05/ftc-finalizes-order-inmarket-prohibiting-it-selling-or-sharing-precise-location-data. Reference catalog checked 2026-12-12.

## Remediation

Collect only required fields, request permissions in context, and implement appropriate retention and deletion. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy.
## Regression Testing

Review the publisher's affected and fixed release information and any documented correction or regression result. Where results are not published, mark them unavailable; do not invent observations. An authorized maintainer may verify the corrected control locally while preserving legitimate behavior. No live-target activity is authorized or execution results claimed here.

## References

- Documented case: FTC-InMarket-2024 — https://www.ftc.gov/news-events/news/press-releases/2024/05/ftc-finalizes-order-inmarket-prohibiting-it-selling-or-sharing-precise-location-data
- Primary expert-maintained reference: MASVS-PRIVACY-1 — https://mas.owasp.org/MASVS/controls/MASVS-PRIVACY-1/ (accessed 2026-12-12; verify applicable edition/revision at review).
- Parent domain: `zs.ref.vuln.mobile`.
- Review record: independent reviewer not assigned; public case provenance is recorded. Independent technical evaluation of the full playbook remains outstanding.
