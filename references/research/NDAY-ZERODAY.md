---
id: zs.ref.vuln.nday
name: nday-zero-day-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# N-Day and 0-Day Playbook

## Overview

N-Day and 0-Day describe publication status, not vulnerability classes. Always pair the
status with a concrete class from `zs.ref.taxonomy.registry`.

## Security Model

An advisory crosses a boundary only when the target runs the affected component on the
affected path with the affected configuration. Knowledge of a CVE is not proof of exposure.

## Technical Background

CVE identifies an advisory; CWE classifies the weakness; NVD and GHSA record affected and
fixed versions. Patch backports can change applicability even when the upstream version looks
vulnerable. Disclosure lifecycle determines when details are available.

### Advisory applicability and maintenance lifecycle

Track the ecosystem and exact component identity, package provenance, vendor advisory, deployed build, affected configuration, fixed release or backport, and evaluation date. CVE is an identifier; it is not itself a severity or proof of local exposure. CWE describes a weakness, while CVSS expresses a severity assessment under stated assumptions. Vendor or distribution advisories can supersede generic version comparisons when patches are backported.

Distinguish known affected, known fixed, not applicable and insufficient evidence. Lack of deployment evidence cannot justify an unaffected verdict; a scanner match cannot justify a confirmed vulnerability. Record provenance for every assertion. Owners should prioritize patching with an inventory, approved change window, rollback plan, dependency and deployment verification, and responsible disclosure process. Do not use publication status as a substitute for the underlying weakness. This document is a research and advisory classification reference rather than an exploitation guide.

### Applicability as an evidence problem

An advisory describes an affected component and conditions under which a weakness exists. Establish component identity (ecosystem, package, vendor and build), version or patch provenance, deployed feature and configuration, and the underlying weakness. Upstream version ranges can differ from a distribution's supported backport status. A release label and the package actually loaded may differ. An advisory's publication date and evaluation date are distinct; preserve both when available.

CVE identifiers, CWE weakness categories and CVSS severity information serve different purposes. An advisory identifier does not establish local exposure; a CWE does not establish severity; CVSS assumptions may not match an application's environment. Use authoritative vendor advisories and distribution records for applicability, while treating database records as supporting references. Resolve conflicting records by documenting the discrepancy and seeking owner-provided evidence.

Publication status is separate from technical class. An unclassified observation may need specialist review before it can be assigned a concrete weakness. Do not infer novelty from the absence of a matching public advisory. Responsible disclosure should follow the owner or program's authorized reporting process, avoiding public release of sensitive details.

## Classification

CL-NDAY is publication-status metadata with no CWE. Record the actual weakness as a concrete registry class; do not use CL-NDAY as the candidate class.

## Root Cause

Unpatched affected code, a reachable vulnerable path, or a configuration that enables the
vulnerable behavior.

## Preconditions

Authorized source or configuration evidence, pinned version, advisory identifier and an
evaluation date.

**Phase boundary:** P04 is read-only and limited to authorized source/configuration review or already supplied redacted observations. State-changing checks, if required, are P06 only, with explicit written authorization, isolation, owner review and cleanup obligations. No live exploitation, credential reuse, real user data or destructive activity is authorized by this playbook.

## Security Controls

Dependency pinning, patch management, backport tracking, configuration hardening and
verification that the fix is deployed.

### Applicability decision matrix

| Evidence state | Permissible conclusion | What remains uncertain |
|---|---|---|
| Version banner only | Component lead | Actual build, patch, reachability |
| Vendor confirms affected package/build | Affected component metadata | Deployment configuration and local impact |
| Owner confirms backport applied | Patch evidence | Whether affected build is still deployed elsewhere |
| Feature documented as disabled | Possible non-applicability | Effective configuration and alternative uses |
| Conflicting vendor/database records | Insufficient evidence | Authoritative applicability |
| Owner-supplied local regression passes | Control holds in tested fixture | Deployment equivalence and coverage |

Use independent fields for advisory applicability and validated impact. Avoid treating an affected component as a confirmed exploit path, or an absent public advisory as proof of zero-day status.

## Evidence Requirements

Advisory ID, affected version, fixed version, reachable path, configuration state and the
observation that proves applicability. Unknown patch state is insufficient evidence, not a kill.

### Control-assurance interpretation

A protective control can reduce exposure without changing the installed package version. Keep advisory applicability, patch state, control outcome and demonstrated impact separate. Use authoritative vendor and owner deployment records, not attempts to evade the compensating control. See zs.ref.controls.evidence and `zs.ref.controls.evidence`. These references do not authorize overcoming protections. In legacy lookup tables, a kill criterion is only valid with independent evidence of the assessed hypothesis; a blocked or identical response alone is inconclusive.

## False Positive

Version banner without a reachable affected path; advisory for a different component or
configuration; patched backport not reflected in the version string.

## False Negative

Vendor backports may not change the version; a patched dependency may still be loaded from
another path; exploitability may depend on a build flag.

## Impact Analysis

State the boundary and impact of the underlying class; publication status alone never
determines severity.

## Lab Case Studies

- Isolated lab image with affected version and reachable path: applicability confirmed.
- Same version with the vulnerable feature disabled: insufficient evidence for impact.
- Backported patch with old version string: no finding after configuration check.

## Remediation

Apply the fixed version or backport, verify load paths and disable vulnerable configuration.

## Regression Testing

Re-check version, path and configuration after the patch; cite the advisory evaluation date.

### Patch and disclosure review

A fictitious distribution advertises an older upstream version but supplies a signed package advisory confirming a backported fix. An owner deployment inventory identifies the exact installed build. This supports patch applicability; it does not prove unrelated configuration is secure. If a second deployment's build is unknown, classify that deployment separately. Remediation should record the accepted package, rollout plan, compatibility impact and evidence that the approved version is actually loaded.

References: [NVD](https://nvd.nist.gov/), [GitHub Security Advisories](https://github.com/advisories) and [NIST SSDF v1.1](https://csrc.nist.gov/pubs/sp/800/218/final). Cite specific vendor advisories and evaluation dates rather than relying on these portal names alone.

## References

MITRE CWE, NVD, GitHub Security Advisories; see `zs.ref.research.advisory`.

A version string is a lead, not a finding. A known CVE still needs a reachable affected
path and demonstrated impact.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Known vulnerable component | Version banner, dependency manifest | Public component with a confirmed reachable call path | Match version against advisory from public data; locate affected path in authorized source | Version only is insufficient; independently established non-applicability resolves the assessed component hypothesis |
| Patch-gap regression | Diff between deployed and patched version | Authentication or authorization bypass reintroduced | Compare public changelog with pinned source | Patch status unknown: mark insufficient evidence, do not kill |
| Unpatched 0-day candidate | Behavior not explained by known classes | Integrity or tenant boundary crossed by novel input | Record differential response with inert input | No observed boundary; only a hypothesis |

Never claim a CVE from a scanner label. Record the advisory ID, affected version, and the
observed path that proves reachability. P06 owns exploitation proof.
