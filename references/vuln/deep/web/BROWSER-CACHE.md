---
id: zs.ref.vuln.deep.web.browser-cache
name: web-browser-cache-assurance
version: 0.1.0
canonical_source: true
domain: web
depth_target: 4
review_status: pending-independent-review
---

# Sensitive browser and service-worker cache retention

Source-informed defensive study draft. Level 4 is a target under `zs.ref.standards.playbook`, not an independently awarded rating. The case is fictional, not a reported incident. Parent reference: `zs.ref.vuln.web`.

## Overview

Browser caches and script-managed caches have separate lifecycles. A service worker can explicitly retain responses independently of normal HTTP cache behavior, so logout and data retention requirements must cover every client storage owner. This study addresses control assurance and evidence interpretation, not exploitation.
## Security Model

The owner defines the protected resource and the allowed policy for sensitive browser and service-worker cache retention. The security decision belongs to the component responsible for the relevant boundary; mere presence of a configuration option does not establish enforcement. HTTP response caching, service-worker caches and application-managed offline data have different expiration mechanisms.
## Technical Background

Browser caches and script-managed caches have separate lifecycles. A service worker can explicitly retain responses independently of normal HTTP cache behavior, so logout and data retention requirements must cover every client storage owner.

HTTP response caching, service-worker caches and application-managed offline data have different expiration mechanisms.

Web applications combine browser security, server-side policy, and intermediary behavior. A server-rendered application relies on template context and response metadata, while a single-page application relies on JavaScript and its network clients; a reverse proxy or CDN can change the effective response. A security property must be evaluated at the component that actually makes the decision, not just where a setting is declared. Browser support and deployment configuration determine whether a particular defensive control applies. A passing local browser or framework fixture is evidence for that version and configuration, not for every endpoint or browser. Keep authentication, authorization, content interpretation, caching, and privacy distinct: a missing defense-in-depth measure does not automatically demonstrate an exploitable boundary failure. The owner should record the legitimate business use, relevant data class, and where policy is enforced. Review only redacted configuration and source material; no live website testing is part of these notes.
## Classification

OWASP HTML5 Security; client storage and cache. This is a control/risk-specific reference; it does not create a new canonical vulnerability class. Use the existing taxonomy only when the actual root cause is supported. Distinguish a configuration gap, a demonstrated weakness and a confirmed impact.

**Indication:** A redacted cache inventory or local logout fixture shows retained artificial private content.
## Root Cause

Sensitive responses are retained outside the documented client data lifecycle. Establish which component owns the decision and whether its effective release configuration actually differs from the approved design. HTTP response caching, service-worker caches and application-managed offline data have different expiration mechanisms.
## Preconditions

P04 is read-only: review authorized owner-provided material, a pinned version and documented policy. P06 requires separately authorized activity under the canonical rules; this study does not authorize any active operation. All examples and regressions use offline artificial records or local mocked components; do not contact targets or use real secrets.
## Security Controls

| Control owner | Expected control | Evidence or local assertion |
|---|---|---|
| Product or system owner | Define the approved policy and exceptions | Versioned policy and designated owner |
| Implementation owner | Enforce the mechanism-specific requirement | Exclude restricted responses from inappropriate cache stores and implement explicit deletion when the policy requires it. |
| Release owner | Verify the actual configuration and version | Pinned release and effective settings |
| Evidence owner | Preserve a redacted and attributable record | Data retention policy, cache ownership, response metadata and local lifecycle assertions with markers. |
| Regression owner | Retain expected normal functionality and denial behavior | A local cache model preserves public content and removes the artificial private marker at logout. |

A control may be compensating rather than primary. Explain its coverage, its operational limits, and any approved exception before judging effectiveness.
## Evidence Requirements

Data retention policy, cache ownership, response metadata and local lifecycle assertions with markers. Record the intended decision, observed result, version, configuration context, and limitations. Keep policy records separate from observations and do not promote a missing artifact into positive evidence of a flaw.
Apply the canonical evidence-interpretation rules in `zs.ref.controls.evidence`. A blocked, identical or inconclusive observation alone does not prove a hypothesis false or a system secure.

## False Positive

A development-only or inapplicable configuration may be mistaken for the effective release policy. An owner-approved exception, if applicable and properly documented, may explain a difference. Confirm the actual component and the scope of the policy before classifying the discrepancy.
## False Negative

One synthetic success cannot cover all implementation variants. HTTP response caching, service-worker caches and application-managed offline data have different expiration mechanisms. Treat unreviewed components and deployment settings as unresolved rather than safe.
## Impact Analysis

Assess consequences only against the relevant protected resource and the owner-defined policy. A redacted cache inventory or local logout fixture shows retained artificial private content. If the supporting evidence establishes only a control gap, report that gap with its uncertainty rather than claiming unauthorized access, compromise or operational harm.
## Lab Case Studies

A fictional portal supports offline public help pages but not retained private account records. This fictional case illustrates the control contract and is not a reproduction of a real incident. A local cache model preserves public content and removes the artificial private marker at logout. Record the intended policy and observed fixture result separately; classify any unresolved deployment applicability as insufficient evidence.
## Remediation

Exclude restricted responses from inappropriate cache stores and implement explicit deletion when the policy requires it. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy.
## Regression Testing

A local cache model preserves public content and removes the artificial private marker at logout. Preserve the expected allowed case as well as the denied case. Verify the corrected local control using artificial records only; do not perform network probes, run unknown artifacts or change a production device.
## References

- Primary expert-maintained reference: OWASP HTML5 Security; client storage and cache — https://cheatsheetseries.owasp.org/cheatsheets/HTML5_Security_Cheat_Sheet.html (accessed 2026-12-12; verify applicable edition/revision at review).
- Parent domain: `zs.ref.vuln.web`.
- Review record: independent reviewer not assigned; claim-to-provision review and real incident study pending. No source's authors have reviewed this new synthesis.
