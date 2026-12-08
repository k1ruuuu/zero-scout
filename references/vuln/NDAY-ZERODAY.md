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

## Classification

CL-NDAY has no CWE and a cross-cutting boundary; attach CL-SSRF, CL-XSS or another concrete
class for the actual finding.

## Root Cause

Unpatched affected code, a reachable vulnerable path, or a configuration that enables the
vulnerable behavior.

## Preconditions

Authorized source or configuration evidence, pinned version, advisory identifier and an
evaluation date.

## Security Controls

Dependency pinning, patch management, backport tracking, configuration hardening and
verification that the fix is deployed.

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

## Remediation

Apply the fixed version or backport, verify load paths and disable vulnerable configuration.

## Regression Testing

Re-check version, path and configuration after the patch; cite the advisory evaluation date.

## References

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
