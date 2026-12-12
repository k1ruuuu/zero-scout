---
id: zs.ref.vuln.deep.web.cors
name: web-cors-assurance
version: 0.1.0
canonical_source: true
domain: web
depth_target: 4
review_status: pending-independent-review
case_evidence_status: documented-public-record
case_record: "CVE-2023-2360"
case_relation: direct
case_source: "https://www.cve.org/CVERecord?id=CVE-2023-2360"
---

# Cross-origin resource sharing misconfiguration

Source-informed defensive study with a documented public case. Level 4 is a target under `zs.ref.standards.playbook`, not an independently awarded rating. Parent reference: `zs.ref.vuln.web`.

## Overview

CORS governs whether browsers expose cross-origin responses to script. It is not a general server authorization mechanism. The effective policy depends on the response headers, browser credential mode, and the sensitivity of the returned data. This study addresses control assurance and evidence interpretation, not exploitation.
## Security Model

The owner defines the protected resource and the allowed policy for cross-origin resource sharing misconfiguration. The security decision belongs to the component responsible for the relevant boundary; mere presence of a configuration option does not establish enforcement. A public read-only API, a credentialed partner frontend, and a same-origin application require different origin policies.
## Technical Background

CORS governs whether browsers expose cross-origin responses to script. It is not a general server authorization mechanism. The effective policy depends on the response headers, browser credential mode, and the sensitivity of the returned data.

A public read-only API, a credentialed partner frontend, and a same-origin application require different origin policies.

Web applications combine browser security, server-side policy, and intermediary behavior. A server-rendered application relies on template context and response metadata, while a single-page application relies on JavaScript and its network clients; a reverse proxy or CDN can change the effective response. A security property must be evaluated at the component that actually makes the decision, not just where a setting is declared. Browser support and deployment configuration determine whether a particular defensive control applies. A passing local browser or framework fixture is evidence for that version and configuration, not for every endpoint or browser. Keep authentication, authorization, content interpretation, caching, and privacy distinct: a missing defense-in-depth measure does not automatically demonstrate an exploitable boundary failure. The owner should record the legitimate business use, relevant data class, and where policy is enforced. Review only redacted configuration and source material; no live website testing is part of these notes.
## Classification

OWASP CORS Security; origin and credentials policy. This is a control/risk-specific reference; it does not create a new canonical vulnerability class. Use the existing taxonomy only when the actual root cause is supported. Distinguish a configuration gap, a demonstrated weakness and a confirmed impact.

**Indication:** Owner-provided configuration shows permissive origin handling on an endpoint carrying restricted information.
## Root Cause

Origin access is broader than the documented data-sharing contract. Establish which component owns the decision and whether its effective release configuration actually differs from the approved design. A public read-only API, a credentialed partner frontend, and a same-origin application require different origin policies.
## Preconditions

P04 is read-only: review authorized owner-provided material, a pinned version and documented policy. P06 requires separately authorized activity under the canonical rules; this study does not authorize any active operation. All examples and regressions use offline artificial records or local mocked components; do not contact targets or use real secrets.
## Security Controls

| Control owner | Expected control | Evidence or local assertion |
|---|---|---|
| Product or system owner | Define the approved policy and exceptions | Versioned policy and designated owner |
| Implementation owner | Enforce the mechanism-specific requirement | Use explicit origin policies for sensitive responses and retain independent server authorization; avoid unnecessary credentialed sharing. |
| Release owner | Verify the actual configuration and version | Pinned release and effective settings |
| Evidence owner | Preserve a redacted and attributable record | Approved origins, data classification, final header policy and mock browser decision; no real account data. |
| Regression owner | Retain expected normal functionality and denial behavior | Publisher advisory, documented correction and approved regression results if available |

A control may be compensating rather than primary. Explain its coverage, its operational limits, and any approved exception before judging effectiveness.
## Evidence Requirements

Approved origins, data classification, final header policy and mock browser decision; no real account data. Record the intended decision, observed result, version, configuration context, and limitations. Keep policy records separate from observations and do not promote a missing artifact into positive evidence of a flaw.
Apply the canonical evidence-interpretation rules in `zs.ref.controls.evidence`. A blocked, identical or inconclusive observation alone does not prove a hypothesis false or a system secure.

## False Positive

A development-only or inapplicable configuration may be mistaken for the effective release policy. An owner-approved exception, if applicable and properly documented, may explain a difference. Confirm the actual component and the scope of the policy before classifying the discrepancy.
## False Negative

One synthetic success cannot cover all implementation variants. A public read-only API, a credentialed partner frontend, and a same-origin application require different origin policies. Treat unreviewed components and deployment settings as unresolved rather than safe.
## Impact Analysis

Assess consequences only against the relevant protected resource and the owner-defined policy. Owner-provided configuration shows permissive origin handling on an endpoint carrying restricted information. If the supporting evidence establishes only a control gap, report that gap with its uncertainty rather than claiming unauthorized access, compromise or operational harm.
## Real-world Case Studies

### CVE-2023-2360

**Record type:** published-vulnerability. **Relation:** directly relevant documented weakness or control finding.

**Documented facts:** Acronis reported sensitive information disclosure associated with CORS misconfiguration.

**Evidence and limitations:** The cited record establishes the reported issue or event, not necessarily actual exploitation. Unless the source explicitly records an incident or assessment, none is asserted. No production logs, target validation or unpublished details were reviewed. Confirm affected and corrected releases from the publisher before drawing deployment conclusions.

**Root-cause and mitigation interpretation:** Use explicit origin policies for sensitive responses and retain independent server authorization; avoid unnecessary credentialed sharing. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy. This is general control guidance, not a claim that the publisher implemented every measure.

**Case provenance:** NVD/CNA record; https://www.cve.org/CVERecord?id=CVE-2023-2360; https://nvd.nist.gov/vuln/detail/CVE-2023-2360. Reference catalog checked 2026-12-12.

## Remediation

Use explicit origin policies for sensitive responses and retain independent server authorization; avoid unnecessary credentialed sharing. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy.
## Regression Testing

Review the publisher's affected and fixed release information and any documented correction or regression result. Where results are not published, mark them unavailable; do not invent observations. An authorized maintainer may verify the corrected control locally while preserving legitimate behavior. No live-target activity is authorized or execution results claimed here.

## References

- Documented case: CVE-2023-2360 — https://www.cve.org/CVERecord?id=CVE-2023-2360
- Case classification or supporting source: https://nvd.nist.gov/vuln/detail/CVE-2023-2360
- Primary expert-maintained reference: OWASP CORS Security; origin and credentials policy — https://cheatsheetseries.owasp.org/cheatsheets/CORS_Security_Cheat_Sheet.html (accessed 2026-12-12; verify applicable edition/revision at review).
- Parent domain: `zs.ref.vuln.web`.
- Review record: independent reviewer not assigned; public case provenance is recorded. Independent technical evaluation of the full playbook remains outstanding.
