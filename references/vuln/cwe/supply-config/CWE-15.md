---
id: zs.ref.vuln.cwe.15
name: cwe-15-assurance
version: 0.1.0
canonical_source: true
domain: web
depth_target: 4
review_status: pending-independent-review
case_evidence_status: documented-public-record
case_record: "CVE-2025-26358"
case_relation: direct
case_source: "https://www.cve.org/CVERecord?id=CVE-2025-26358"
---

# CWE-15: External control of configuration settings

Defensive study based on the MITRE CWE 5.0 entry and a documented public case. Level 4 is a planning target under `zs.ref.standards.playbook`, not an independently certified rating. Parent reference: `zs.ref.vuln.supply-chain`.

## Overview

Security-relevant settings need a clear ownership and authorization contract distinct from ordinary user preferences. The subject is a root-cause weakness concept, not a declaration that any particular product is vulnerable.

## Security Model

The responsible owner defines the permitted behavior and the component that enforces it. Administrative settings and tenant-scoped preferences have different policy owners. A policy discrepancy must be assessed against its effective implementation and intended protection boundary.

## Technical Background

Security-relevant settings need a clear ownership and authorization contract distinct from ordinary user preferences.

Administrative settings and tenant-scoped preferences have different policy owners.

Supply-chain and configuration assurance extends from component selection through build, deployment, maintenance and retirement. Each stage has an owner, intended provenance and an acceptance contract. Integrity checks relate data to expected bytes; publisher authentication and component trust require additional evidence. A component may be supported but still inappropriate for a particular threat model, or an unsupported component may require compensating operational measures while replacement is planned. Version information alone does not establish reachability or impact of an advisory. Development and production profiles have separate responsibilities, and initial defaults should not silently create unsafe release conditions. Review effective configuration, dependency inventories, release provenance and support statements using sanitized artifacts. Local tests can verify policy decisions with artificial records without acquiring or executing unknown code. A review must document outstanding uncertainty and owner-approved exceptions instead of equating a process deficiency with confirmed compromise.

## Classification

MITRE CWE-15, release 5.0. Consult the primary entry's abstraction, relationships and mapping guidance before assigning this ID to an actual vulnerability. A specific child may be more appropriate; no new Zero-Scout canonical class is created. **Indication:** An external input is permitted to control a protected setting outside its intended contract. Treat this as a hypothesis until supported by the actual policy and evidence.

## Root Cause

An external input is permitted to control a protected setting outside its intended contract. Establish the implementation or configuration that owns this decision and distinguish an upstream cause from downstream symptoms. Administrative settings and tenant-scoped preferences have different policy owners.

## Preconditions

P04 is read-only: review owner-provided source, policy, pinned release, and redacted evidence. P06 requires separate authorization under the canonical rules; this study authorizes no active operation. Use artificial data and offline local models only.

## Security Controls

| Control owner | Expected control | Supporting artifact |
|---|---|---|
| Product owner | Define approved invariant and exceptions | Versioned policy |
| Implementation owner | Correct the weakness-specific decision | Separate protected settings from user inputs and enforce approved configuration authority. |
| Release owner | Review applicable implementation variant | Pinned version and effective configuration |
| Evidence owner | Preserve only relevant redacted records | Provide settings inventory and artificial configuration decisions. |
| Regression owner | Preserve allowed behavior and required denial or error | Publisher advisory, documented correction and approved regression results if available |

Document implementation limitations and whether a compensating control is applicable; a control declaration is not proof of enforcement.

## Evidence Requirements

Provide settings inventory and artificial configuration decisions. Record the intended contract, observed decision, provenance and version. Distinguish absence of evidence, contradictory evidence and supported defect evidence. Use `zs.ref.controls.evidence` for interpretation; blocked or inconclusive observations alone do not resolve a hypothesis.

## False Positive

A development-only configuration, an intentionally permitted operation, or an inapplicable interpretation of the policy may appear deficient. Establish the actual component and applicable contract first. Administrative settings and tenant-scoped preferences have different policy owners.

## False Negative

A local assertion covers only its declared model and conditions. Administrative settings and tenant-scoped preferences have different policy owners. Do not extrapolate to other implementations or unreviewed paths.

## Impact Analysis

Tie any claimed effect to the violated security property, affected resource and proven applicability. An external input is permitted to control a protected setting outside its intended contract. An observed control gap does not by itself prove compromise, unauthorized data access or operational harm.

## Real-world Case Studies

### CVE-2025-26358

**Record type:** published-vulnerability. **Relation:** directly relevant documented weakness or control finding.

**Documented facts:** Q-Free MaxTime through 2.11.0 had a reported system configuration authorization defect.

**Evidence and limitations:** The cited record establishes the reported issue or event, not necessarily actual exploitation. Unless the source explicitly records an incident or assessment, none is asserted. No production logs, target validation or unpublished details were reviewed. Confirm affected and corrected releases from the publisher before drawing deployment conclusions.

**Root-cause and mitigation interpretation:** Separate protected settings from user inputs and enforce approved configuration authority. Assign ownership, review implementation variants and document release and migration tradeoffs. This is general control guidance, not a claim that the publisher implemented every measure.

**Case provenance:** NVD/CNA record; https://www.cve.org/CVERecord?id=CVE-2025-26358; https://nvd.nist.gov/vuln/detail/CVE-2025-26358. Reference catalog checked 2026-12-12.

## Remediation

Separate protected settings from user inputs and enforce approved configuration authority. Assign ownership, review implementation variants and document release and migration tradeoffs.

## Regression Testing

Review the publisher's affected and fixed release information and any documented correction or regression result. Where results are not published, mark them unavailable; do not invent observations. An authorized maintainer may verify the corrected control locally while preserving legitimate behavior. No live-target activity is authorized or execution results claimed here.

## References

- Documented case: CVE-2025-26358 — https://www.cve.org/CVERecord?id=CVE-2025-26358
- Case classification or supporting source: https://nvd.nist.gov/vuln/detail/CVE-2025-26358
- MITRE CWE-15, CWE 5.0: https://cwe.mitre.org/data/definitions/15.html (primary definition checked 2026-12-12; verify mapping guidance and applicable edition).
- Parent domain: `zs.ref.vuln.supply-chain`.
- Independent reviewer: not assigned. Public case provenance is recorded; independent technical evaluation of the full playbook remains outstanding.

