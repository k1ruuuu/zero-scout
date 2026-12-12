---
id: zs.ref.vuln.deep.web.csrf
name: web-csrf-assurance
version: 0.1.0
canonical_source: true
domain: web
depth_target: 4
review_status: pending-independent-review
---

# Cross-site request forgery and transaction intent

Source-informed defensive study draft. Level 4 is a target under `zs.ref.standards.playbook`, not an independently awarded rating. The case is fictional, not a reported incident. Parent reference: `zs.ref.vuln.web`.

## Overview

Browsers can attach ambient credentials to requests. The presence of a valid session is not the same as evidence that a user intended a particular state change. The server must enforce a request-intent policy appropriate to the credential model. This study addresses control assurance and evidence interpretation, not exploitation.
## Security Model

The owner defines the protected resource and the allowed policy for cross-site request forgery and transaction intent. The security decision belongs to the component responsible for the relevant boundary; mere presence of a configuration option does not establish enforcement. Cookie-authenticated forms, same-origin script clients, and integrations with explicit credentials have different requirements.
## Technical Background

Browsers can attach ambient credentials to requests. The presence of a valid session is not the same as evidence that a user intended a particular state change. The server must enforce a request-intent policy appropriate to the credential model.

Cookie-authenticated forms, same-origin script clients, and integrations with explicit credentials have different requirements.

Web applications combine browser security, server-side policy, and intermediary behavior. A server-rendered application relies on template context and response metadata, while a single-page application relies on JavaScript and its network clients; a reverse proxy or CDN can change the effective response. A security property must be evaluated at the component that actually makes the decision, not just where a setting is declared. Browser support and deployment configuration determine whether a particular defensive control applies. A passing local browser or framework fixture is evidence for that version and configuration, not for every endpoint or browser. Keep authentication, authorization, content interpretation, caching, and privacy distinct: a missing defense-in-depth measure does not automatically demonstrate an exploitable boundary failure. The owner should record the legitimate business use, relevant data class, and where policy is enforced. Review only redacted configuration and source material; no live website testing is part of these notes.
## Classification

OWASP CSRF Prevention; robust defenses. This is a control/risk-specific reference; it does not create a new canonical vulnerability class. Use the existing taxonomy only when the actual root cause is supported. Distinguish a configuration gap, a demonstrated weakness and a confirmed impact.

**Indication:** The owner supplies a route policy and a local test report showing no request-intent decision for a protected operation.
## Root Cause

State-changing handlers rely solely on ambient authentication without a suitable request-intent control. Establish which component owns the decision and whether its effective release configuration actually differs from the approved design. Cookie-authenticated forms, same-origin script clients, and integrations with explicit credentials have different requirements.
## Preconditions

P04 is read-only: review authorized owner-provided material, a pinned version and documented policy. P06 requires separately authorized activity under the canonical rules; this study does not authorize any active operation. All examples and regressions use offline artificial records or local mocked components; do not contact targets or use real secrets.
## Security Controls

| Control owner | Expected control | Evidence or local assertion |
|---|---|---|
| Product or system owner | Define the approved policy and exceptions | Versioned policy and designated owner |
| Implementation owner | Enforce the mechanism-specific requirement | Use framework-supported CSRF protection, appropriate cookie attributes, and explicit exception policies for integrations. |
| Release owner | Verify the actual configuration and version | Pinned release and effective settings |
| Evidence owner | Preserve a redacted and attributable record | Route semantics, authentication model, supported browser policy and positive/negative local controller results. |
| Regression owner | Retain expected normal functionality and denial behavior | The local controller accepts a legitimate request context and rejects a missing required intent assertion. |

A control may be compensating rather than primary. Explain its coverage, its operational limits, and any approved exception before judging effectiveness.
## Evidence Requirements

Route semantics, authentication model, supported browser policy and positive/negative local controller results. Record the intended decision, observed result, version, configuration context, and limitations. Keep policy records separate from observations and do not promote a missing artifact into positive evidence of a flaw.
Apply the canonical evidence-interpretation rules in `zs.ref.controls.evidence`. A blocked, identical or inconclusive observation alone does not prove a hypothesis false or a system secure.

## False Positive

A development-only or inapplicable configuration may be mistaken for the effective release policy. An owner-approved exception, if applicable and properly documented, may explain a difference. Confirm the actual component and the scope of the policy before classifying the discrepancy.
## False Negative

One synthetic success cannot cover all implementation variants. Cookie-authenticated forms, same-origin script clients, and integrations with explicit credentials have different requirements. Treat unreviewed components and deployment settings as unresolved rather than safe.
## Impact Analysis

Assess consequences only against the relevant protected resource and the owner-defined policy. The owner supplies a route policy and a local test report showing no request-intent decision for a protected operation. If the supporting evidence establishes only a control gap, report that gap with its uncertainty rather than claiming unauthorized access, compromise or operational harm.
## Lab Case Studies

A fictional preferences portal permits authenticated users to change their own display settings. This fictional case illustrates the control contract and is not a reproduction of a real incident. The local controller accepts a legitimate request context and rejects a missing required intent assertion. Record the intended policy and observed fixture result separately; classify any unresolved deployment applicability as insufficient evidence.
## Remediation

Use framework-supported CSRF protection, appropriate cookie attributes, and explicit exception policies for integrations. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy.
## Regression Testing

The local controller accepts a legitimate request context and rejects a missing required intent assertion. Preserve the expected allowed case as well as the denied case. Verify the corrected local control using artificial records only; do not perform network probes, run unknown artifacts or change a production device.
## References

- Primary expert-maintained reference: OWASP CSRF Prevention; robust defenses — https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html (accessed 2026-12-12; verify applicable edition/revision at review).
- Parent domain: `zs.ref.vuln.web`.
- Review record: independent reviewer not assigned; claim-to-provision review and real incident study pending. No source's authors have reviewed this new synthesis.
