---
id: zs.ref.vuln.deep.web.frame-policy
name: web-frame-policy-assurance
version: 0.1.0
canonical_source: true
domain: web
depth_target: 4
review_status: pending-independent-review
case_evidence_status: documented-public-record
case_record: "CVE-2017-5697"
case_relation: direct
case_source: "https://www.cve.org/CVERecord?id=CVE-2017-5697"
---

# Clickjacking and framing policy

Source-informed defensive study with a documented public case. Level 4 is a target under `zs.ref.standards.playbook`, not an independently awarded rating. Parent reference: `zs.ref.vuln.web`.

## Overview

A browser can render one document inside another. A sensitive user interface needs a clear policy about which parent contexts may embed it; visual layering is distinct from the server's authentication decision. This study addresses control assurance and evidence interpretation, not exploitation.
## Security Model

The owner defines the protected resource and the allowed policy for clickjacking and framing policy. The security decision belongs to the component responsible for the relevant boundary; mere presence of a configuration option does not establish enforcement. Legacy frame restrictions and CSP frame-ancestors policies have different expressiveness and browser compatibility.
## Technical Background

A browser can render one document inside another. A sensitive user interface needs a clear policy about which parent contexts may embed it; visual layering is distinct from the server's authentication decision.

Legacy frame restrictions and CSP frame-ancestors policies have different expressiveness and browser compatibility.

Web applications combine browser security, server-side policy, and intermediary behavior. A server-rendered application relies on template context and response metadata, while a single-page application relies on JavaScript and its network clients; a reverse proxy or CDN can change the effective response. A security property must be evaluated at the component that actually makes the decision, not just where a setting is declared. Browser support and deployment configuration determine whether a particular defensive control applies. A passing local browser or framework fixture is evidence for that version and configuration, not for every endpoint or browser. Keep authentication, authorization, content interpretation, caching, and privacy distinct: a missing defense-in-depth measure does not automatically demonstrate an exploitable boundary failure. The owner should record the legitimate business use, relevant data class, and where policy is enforced. Review only redacted configuration and source material; no live website testing is part of these notes.
## Classification

OWASP Clickjacking Defense; frame restrictions. This is a control/risk-specific reference; it does not create a new canonical vulnerability class. Use the existing taxonomy only when the actual root cause is supported. Distinguish a configuration gap, a demonstrated weakness and a confirmed impact.

**Indication:** A sanitized response configuration or local browser report records unintended framing permission.
## Root Cause

Sensitive views lack an effective framing policy appropriate to their intended embedding context. Establish which component owns the decision and whether its effective release configuration actually differs from the approved design. Legacy frame restrictions and CSP frame-ancestors policies have different expressiveness and browser compatibility.
## Preconditions

P04 is read-only: review authorized owner-provided material, a pinned version and documented policy. P06 requires separately authorized activity under the canonical rules; this study does not authorize any active operation. All examples and regressions use offline artificial records or local mocked components; do not contact targets or use real secrets.
## Security Controls

| Control owner | Expected control | Evidence or local assertion |
|---|---|---|
| Product or system owner | Define the approved policy and exceptions | Versioned policy and designated owner |
| Implementation owner | Enforce the mechanism-specific requirement | Set an appropriate framing policy consistently, including error and alternate responses; document legitimate embedding. |
| Release owner | Verify the actual configuration and version | Pinned release and effective settings |
| Evidence owner | Preserve a redacted and attributable record | Owner embedding requirements, final response headers and a local browser assertion using synthetic pages. |
| Regression owner | Retain expected normal functionality and denial behavior | Publisher advisory, documented correction and approved regression results if available |

A control may be compensating rather than primary. Explain its coverage, its operational limits, and any approved exception before judging effectiveness.
## Evidence Requirements

Owner embedding requirements, final response headers and a local browser assertion using synthetic pages. Record the intended decision, observed result, version, configuration context, and limitations. Keep policy records separate from observations and do not promote a missing artifact into positive evidence of a flaw.
Apply the canonical evidence-interpretation rules in `zs.ref.controls.evidence`. A blocked, identical or inconclusive observation alone does not prove a hypothesis false or a system secure.

## False Positive

A development-only or inapplicable configuration may be mistaken for the effective release policy. An owner-approved exception, if applicable and properly documented, may explain a difference. Confirm the actual component and the scope of the policy before classifying the discrepancy.
## False Negative

One synthetic success cannot cover all implementation variants. Legacy frame restrictions and CSP frame-ancestors policies have different expressiveness and browser compatibility. Treat unreviewed components and deployment settings as unresolved rather than safe.
## Impact Analysis

Assess consequences only against the relevant protected resource and the owner-defined policy. A sanitized response configuration or local browser report records unintended framing permission. If the supporting evidence establishes only a control gap, report that gap with its uncertainty rather than claiming unauthorized access, compromise or operational harm.
## Real-world Case Studies

### CVE-2017-5697

**Record type:** published-vulnerability. **Relation:** directly relevant documented weakness or control finding.

**Documented facts:** A firmware web interface did not adequately restrict framing.

**Evidence and limitations:** The cited record establishes the reported issue or event, not necessarily actual exploitation. Unless the source explicitly records an incident or assessment, none is asserted. No production logs, target validation or unpublished details were reviewed. Confirm affected and corrected releases from the publisher before drawing deployment conclusions.

**Root-cause and mitigation interpretation:** Set an appropriate framing policy consistently, including error and alternate responses; document legitimate embedding. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy. This is general control guidance, not a claim that the publisher implemented every measure.

**Case provenance:** MITRE CWE 5.0 Selected Observed Examples (catalog cross-reference); https://www.cve.org/CVERecord?id=CVE-2017-5697; https://cwe.mitre.org/data/definitions/1021.html. Reference catalog checked 2026-12-12.

## Remediation

Set an appropriate framing policy consistently, including error and alternate responses; document legitimate embedding. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy.
## Regression Testing

Review the publisher's affected and fixed release information and any documented correction or regression result. Where results are not published, mark them unavailable; do not invent observations. An authorized maintainer may verify the corrected control locally while preserving legitimate behavior. No live-target activity is authorized or execution results claimed here.

## References

- Documented case: CVE-2017-5697 — https://www.cve.org/CVERecord?id=CVE-2017-5697
- Case classification or supporting source: https://cwe.mitre.org/data/definitions/1021.html
- Primary expert-maintained reference: OWASP Clickjacking Defense; frame restrictions — https://cheatsheetseries.owasp.org/cheatsheets/Clickjacking_Defense_Cheat_Sheet.html (accessed 2026-12-12; verify applicable edition/revision at review).
- Parent domain: `zs.ref.vuln.web`.
- Review record: independent reviewer not assigned; public case provenance is recorded. Independent technical evaluation of the full playbook remains outstanding.
