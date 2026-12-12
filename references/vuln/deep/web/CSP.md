---
id: zs.ref.vuln.deep.web.csp
name: web-csp-assurance
version: 0.1.0
canonical_source: true
domain: web
depth_target: 4
review_status: pending-independent-review
case_evidence_status: documented-public-record
case_record: "CVE-2025-5806"
case_relation: direct
case_source: "https://www.cve.org/CVERecord?id=CVE-2025-5806"
---

# Content Security Policy configuration gaps

Source-informed defensive study with a documented public case. Level 4 is a target under `zs.ref.standards.playbook`, not an independently awarded rating. Parent reference: `zs.ref.vuln.web`.

## Overview

CSP constrains which browser resources and behaviors are allowed. A report-only policy records violations without necessarily enforcing them. CSP is defense in depth and does not replace correct output handling or access control. This study addresses control assurance and evidence interpretation, not exploitation.
## Security Model

The owner defines the protected resource and the allowed policy for content security policy configuration gaps. The security decision belongs to the component responsible for the relevant boundary; mere presence of a configuration option does not establish enforcement. Server-side header policies, report-only rollout, and per-application policies differ in enforcement and operational tradeoffs.
## Technical Background

CSP constrains which browser resources and behaviors are allowed. A report-only policy records violations without necessarily enforcing them. CSP is defense in depth and does not replace correct output handling or access control.

Server-side header policies, report-only rollout, and per-application policies differ in enforcement and operational tradeoffs.

Web applications combine browser security, server-side policy, and intermediary behavior. A server-rendered application relies on template context and response metadata, while a single-page application relies on JavaScript and its network clients; a reverse proxy or CDN can change the effective response. A security property must be evaluated at the component that actually makes the decision, not just where a setting is declared. Browser support and deployment configuration determine whether a particular defensive control applies. A passing local browser or framework fixture is evidence for that version and configuration, not for every endpoint or browser. Keep authentication, authorization, content interpretation, caching, and privacy distinct: a missing defense-in-depth measure does not automatically demonstrate an exploitable boundary failure. The owner should record the legitimate business use, relevant data class, and where policy is enforced. Review only redacted configuration and source material; no live website testing is part of these notes.
## Classification

OWASP Content Security Policy; defense in depth. This is a control/risk-specific reference; it does not create a new canonical vulnerability class. Use the existing taxonomy only when the actual root cause is supported. Distinguish a configuration gap, a demonstrated weakness and a confirmed impact.

**Indication:** A supplied deployment header report reveals policy drift or inconsistent delivery.
## Root Cause

An effective resource policy does not match the intended browser capability restrictions. Establish which component owns the decision and whether its effective release configuration actually differs from the approved design. Server-side header policies, report-only rollout, and per-application policies differ in enforcement and operational tradeoffs.
## Preconditions

P04 is read-only: review authorized owner-provided material, a pinned version and documented policy. P06 requires separately authorized activity under the canonical rules; this study does not authorize any active operation. All examples and regressions use offline artificial records or local mocked components; do not contact targets or use real secrets.
## Security Controls

| Control owner | Expected control | Evidence or local assertion |
|---|---|---|
| Product or system owner | Define the approved policy and exceptions | Versioned policy and designated owner |
| Implementation owner | Enforce the mechanism-specific requirement | Use an application-appropriate enforced policy, manage legitimate resource dependencies, and retain safe rendering controls. |
| Release owner | Verify the actual configuration and version | Pinned release and effective settings |
| Evidence owner | Preserve a redacted and attributable record | Approved resource inventory, final effective headers, enforcement mode and a local policy report. |
| Regression owner | Retain expected normal functionality and denial behavior | Publisher advisory, documented correction and approved regression results if available |

A control may be compensating rather than primary. Explain its coverage, its operational limits, and any approved exception before judging effectiveness.
## Evidence Requirements

Approved resource inventory, final effective headers, enforcement mode and a local policy report. Record the intended decision, observed result, version, configuration context, and limitations. Keep policy records separate from observations and do not promote a missing artifact into positive evidence of a flaw.
Apply the canonical evidence-interpretation rules in `zs.ref.controls.evidence`. A blocked, identical or inconclusive observation alone does not prove a hypothesis false or a system secure.

## False Positive

A development-only or inapplicable configuration may be mistaken for the effective release policy. An owner-approved exception, if applicable and properly documented, may explain a difference. Confirm the actual component and the scope of the policy before classifying the discrepancy.
## False Negative

One synthetic success cannot cover all implementation variants. Server-side header policies, report-only rollout, and per-application policies differ in enforcement and operational tradeoffs. Treat unreviewed components and deployment settings as unresolved rather than safe.
## Impact Analysis

Assess consequences only against the relevant protected resource and the owner-defined policy. A supplied deployment header report reveals policy drift or inconsistent delivery. If the supporting evidence establishes only a control gap, report that gap with its uncertainty rather than claiming unauthorized access, compromise or operational harm.
## Real-world Case Studies

### CVE-2025-5806

**Record type:** published-vulnerability. **Relation:** directly relevant documented weakness or control finding.

**Documented facts:** Jenkins Gatling Plugin served report content outside the intended CSP protections, with a reported XSS vulnerability.

**Evidence and limitations:** The cited record establishes the reported issue or event, not necessarily actual exploitation. Unless the source explicitly records an incident or assessment, none is asserted. No production logs, target validation or unpublished details were reviewed. Confirm affected and corrected releases from the publisher before drawing deployment conclusions.

**Root-cause and mitigation interpretation:** Use an application-appropriate enforced policy, manage legitimate resource dependencies, and retain safe rendering controls. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy. This is general control guidance, not a claim that the publisher implemented every measure.

**Case provenance:** NVD/CNA record; https://www.cve.org/CVERecord?id=CVE-2025-5806; https://nvd.nist.gov/vuln/detail/CVE-2025-5806. Reference catalog checked 2026-12-12.

## Remediation

Use an application-appropriate enforced policy, manage legitimate resource dependencies, and retain safe rendering controls. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy.
## Regression Testing

Review the publisher's affected and fixed release information and any documented correction or regression result. Where results are not published, mark them unavailable; do not invent observations. An authorized maintainer may verify the corrected control locally while preserving legitimate behavior. No live-target activity is authorized or execution results claimed here.

## References

- Documented case: CVE-2025-5806 — https://www.cve.org/CVERecord?id=CVE-2025-5806
- Case classification or supporting source: https://nvd.nist.gov/vuln/detail/CVE-2025-5806
- Primary expert-maintained reference: OWASP Content Security Policy; defense in depth — https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html (accessed 2026-12-12; verify applicable edition/revision at review).
- Parent domain: `zs.ref.vuln.web`.
- Review record: independent reviewer not assigned; public case provenance is recorded. Independent technical evaluation of the full playbook remains outstanding.
