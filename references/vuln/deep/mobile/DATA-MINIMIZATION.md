---
id: zs.ref.vuln.deep.mobile.data-minimization
name: mobile-data-minimization-assurance
version: 0.1.0
canonical_source: true
domain: mobile
depth_target: 4
review_status: pending-independent-review
---

# Mobile excessive data collection and permissions

Source-informed defensive study draft. Level 4 is a target under `zs.ref.standards.playbook`, not an independently awarded rating. The case is fictional, not a reported incident. Parent reference: `zs.ref.vuln.mobile`.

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
| Regression owner | Retain expected normal functionality and denial behavior | A local data-contract test permits the required synthetic preference and excludes unnecessary fields. |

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
## Lab Case Studies

A fictional weather app uses an approximate location preference rather than collecting unrelated contact records. This fictional case illustrates the control contract and is not a reproduction of a real incident. A local data-contract test permits the required synthetic preference and excludes unnecessary fields. Record the intended policy and observed fixture result separately; classify any unresolved deployment applicability as insufficient evidence.
## Remediation

Collect only required fields, request permissions in context, and implement appropriate retention and deletion. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy.
## Regression Testing

A local data-contract test permits the required synthetic preference and excludes unnecessary fields. Preserve the expected allowed case as well as the denied case. Verify the corrected local control using artificial records only; do not perform network probes, run unknown artifacts or change a production device.
## References

- Primary expert-maintained reference: MASVS-PRIVACY-1 — https://mas.owasp.org/MASVS/controls/MASVS-PRIVACY-1/ (accessed 2026-12-12; verify applicable edition/revision at review).
- Parent domain: `zs.ref.vuln.mobile`.
- Review record: independent reviewer not assigned; claim-to-provision review and real incident study pending. No source's authors have reviewed this new synthesis.
