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

### Advanced mechanism and trust model

Separate weakness identity from disclosure status, affected component from deployed build, and applicability from impact. CVE is a vulnerability identifier, CWE a weakness classification and CVSS a severity framework under stated assumptions. Vendor and distribution package versions can differ from upstream version ranges. Establish the advisory evaluation date, component provenance, supported build and configuration evidence.

## Classification

CL-NDAY has no CWE and a cross-cutting boundary; attach CL-SSRF, CL-XSS or another concrete
class for the actual finding.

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

### Advanced control assurance

| Control area | Design invariant and rationale | Defensive verification evidence |
|---|---|---|
| Component identity | Record package ecosystem, vendor, component name and artifact/build identity; similar names may represent different projects. | Review owner inventory, pinned manifest and vendor records. |
| Version and backport | Upstream version comparison is insufficient when a vendor has backported a fix or changed package numbering. | Review vendor release/advisory records and owner-provided package provenance. |
| Configuration applicability | A listed affected component may have an affected feature disabled or a different supported configuration. | Review effective configuration and release evidence; distinguish disabled feature from patched code. |
| Evidence classification | Record affected, fixed, not applicable or insufficient evidence with explicit reasoning and provenance. | Require owner-reviewed records for each conclusion; a scanner label does not establish deployment impact. |
| Severity and prioritization | Published severity is context, not the target's actual impact. Consider data sensitivity, affected component and owner-approved remediation priority. | Document assumptions and distinguish advisory severity from local assessment. |
| Patch and disclosure lifecycle | Track supported fixes, rollout owner, verification and rollback; handle unknown or unpublished issues through owner-approved disclosure. | Review synthetic patch-tracking records and release verification; no exploit development or deployment probing. |

## Evidence Requirements

Advisory ID, affected version, fixed version, reachable path, configuration state and the
observation that proves applicability. Unknown patch state is insufficient evidence, not a kill.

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

### Worked assurance case

A banner reports an upstream version within an advisory range, but the distribution package has a vendor-specific suffix. An owner-supplied security bulletin and package changelog establish a backported correction. Treat the specific build as fixed only when provenance matches. If the installed build is unknown, the verdict is insufficient evidence, not confirmed vulnerability.

**Decision rule:** distinguish a documented control defect, expected behavior, insufficient evidence and a confirmed defect in a synthetic fixture. Never infer production impact from the fixture alone.

## Remediation

Apply the fixed version or backport, verify load paths and disable vulnerable configuration.

## Regression Testing

Re-check version, path and configuration after the patch; cite the advisory evaluation date.

### Acceptance and regression contract

Preserve positive and negative local controls; record version, policy identifier, fixture provenance, expected result, actual result and remaining coverage gaps. A passing test covers only its stated invariant. P04 remains read-only; changes to real deployments require separate owner authorization and rollback.

## References

[NVD](https://nvd.nist.gov/) and [GitHub Security Advisories](https://github.com/advisories) are indexing sources; verify applicability with the vendor's dated advisory and package/build evidence. [SSDF 1.1](https://csrc.nist.gov/pubs/sp/800/218/final) provides lifecycle context.


MITRE CWE, NVD, GitHub Security Advisories; see `zs.ref.research.advisory`.

A version string is a lead, not a finding. A known CVE still needs a reachable affected
path and demonstrated impact.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Known vulnerable component | Version banner, dependency manifest | Public component with a confirmed reachable call path | Match version against advisory from public data; locate affected path in authorized source | Version only; no reachable affected route |
| Patch-gap regression | Diff between deployed and patched version | Authentication or authorization bypass reintroduced | Compare public changelog with pinned source | Patch status unknown: mark insufficient evidence, do not kill |
| Unpatched 0-day candidate | Behavior not explained by known classes | Integrity or tenant boundary crossed by novel input | Record differential response with inert input | No observed boundary; only a hypothesis |

Never claim a CVE from a scanner label. Record the advisory ID, affected version, and the
observed path that proves reachability. P06 owns exploitation proof.
