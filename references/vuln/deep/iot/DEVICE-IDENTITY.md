---
id: zs.ref.vuln.deep.iot.device-identity
name: iot-device-identity-assurance
version: 0.1.0
canonical_source: true
domain: iot
depth_target: 4
review_status: pending-independent-review
case_evidence_status: documented-public-record
case_record: "CVE-2025-29628"
case_relation: related
case_source: "https://www.cve.org/CVERecord?id=CVE-2025-29628"
---

# Device identity lifecycle and uniqueness

Source-informed defensive study with a documented public case. Level 4 is a target under `zs.ref.standards.playbook`, not an independently awarded rating. Parent reference: `zs.ref.vuln.iot`.

## Overview

Device identity connects a physical unit with logical inventory and management records. Identifiers may have distinct purposes and are not necessarily secrets or authentication credentials. This study addresses control assurance and evidence interpretation, not exploitation.
## Security Model

The owner defines the protected resource and the allowed policy for device identity lifecycle and uniqueness. The security decision belongs to the component responsible for the relevant boundary; mere presence of a configuration option does not establish enforcement. Factory serial identifiers, provisioned service identities and replacement units have different lifecycle rules.
## Technical Background

Device identity connects a physical unit with logical inventory and management records. Identifiers may have distinct purposes and are not necessarily secrets or authentication credentials.

Factory serial identifiers, provisioned service identities and replacement units have different lifecycle rules.

An IoT product includes a device, firmware, physical interfaces, management services, and sometimes a companion application or cloud service. Security requirements depend on the device purpose, deployment environment, connectivity, lifetime and safety obligations. A control in the cloud does not establish the same protection for a local device interface, and physical protections do not automatically cover remote administration. Manufacturer support and owner configuration both influence the actual device state. Distinguish identification from authentication, software integrity from update availability, and a security requirement from a demonstrated vulnerability. The NIST catalog provides a starting point that must be tailored to an organization's use case. Use manufacturer documentation, owner-supplied firmware metadata and isolated simulated components, not an operational device or physical process. A review must state whether an observed deficiency affects only a development configuration or a supported release.
## Classification

NIST technical catalog: Device Identification. This is a control/risk-specific reference; it does not create a new canonical vulnerability class. Use the existing taxonomy only when the actual root cause is supported. Distinguish a configuration gap, a demonstrated weakness and a confirmed impact.

**Indication:** A supplied synthetic inventory has ambiguous or stale identity assignments.
## Root Cause

Provisioning does not preserve the approved association between device and identity. Establish which component owns the decision and whether its effective release configuration actually differs from the approved design. Factory serial identifiers, provisioned service identities and replacement units have different lifecycle rules.
## Preconditions

P04 is read-only: review authorized owner-provided material, a pinned version and documented policy. P06 requires separately authorized activity under the canonical rules; this study does not authorize any active operation. All examples and regressions use offline artificial records or local mocked components; do not contact targets or use real secrets.
## Security Controls

| Control owner | Expected control | Evidence or local assertion |
|---|---|---|
| Product or system owner | Define the approved policy and exceptions | Versioned policy and designated owner |
| Implementation owner | Enforce the mechanism-specific requirement | Maintain unique appropriate identifiers and controlled reassignment and retirement. |
| Release owner | Verify the actual configuration and version | Pinned release and effective settings |
| Evidence owner | Preserve a redacted and attributable record | Identifier policy, provisioning records and artificial inventory reconciliation. |
| Regression owner | Retain expected normal functionality and denial behavior | Publisher advisory, documented correction and approved regression results if available |

A control may be compensating rather than primary. Explain its coverage, its operational limits, and any approved exception before judging effectiveness.
## Evidence Requirements

Identifier policy, provisioning records and artificial inventory reconciliation. Record the intended decision, observed result, version, configuration context, and limitations. Keep policy records separate from observations and do not promote a missing artifact into positive evidence of a flaw.
Apply the canonical evidence-interpretation rules in `zs.ref.controls.evidence`. A blocked, identical or inconclusive observation alone does not prove a hypothesis false or a system secure.

## False Positive

A development-only or inapplicable configuration may be mistaken for the effective release policy. An owner-approved exception, if applicable and properly documented, may explain a difference. Confirm the actual component and the scope of the policy before classifying the discrepancy.
## False Negative

One synthetic success cannot cover all implementation variants. Factory serial identifiers, provisioned service identities and replacement units have different lifecycle rules. Treat unreviewed components and deployment settings as unresolved rather than safe.
## Impact Analysis

Assess consequences only against the relevant protected resource and the owner-defined policy. A supplied synthetic inventory has ambiguous or stale identity assignments. If the supporting evidence establishes only a control gap, report that gap with its uncertainty rather than claiming unauthorized access, compromise or operational harm.
## Real-world Case Studies

### CVE-2025-29628

**Record type:** published-vulnerability. **Relation:** related control lesson, not an exact classification.

**Documented facts:** Gardyn's device-to-cloud connection credential was exposed to insecure transport; this illustrates identity-credential protection, not duplicate device identifiers.

**Evidence and limitations:** The cited record establishes the reported issue or event, not necessarily actual exploitation. Unless the source explicitly records an incident or assessment, none is asserted. No production logs, target validation or unpublished details were reviewed. Confirm affected and corrected releases from the publisher before drawing deployment conclusions.

**Root-cause and mitigation interpretation:** This is a design comparison, not an official mapping to the playbook classification. Maintain unique appropriate identifiers and controlled reassignment and retirement. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy. This is general control guidance, not a claim that the publisher implemented every measure.

**Case provenance:** NVD/CNA record; https://www.cve.org/CVERecord?id=CVE-2025-29628; https://nvd.nist.gov/vuln/detail/CVE-2025-29628. Reference catalog checked 2026-12-12.

## Remediation

Maintain unique appropriate identifiers and controlled reassignment and retirement. Record the responsible owner and version, consider the implementation variants described above, and document any operational tradeoff before changing the policy.
## Regression Testing

Review the publisher's affected and fixed release information and any documented correction or regression result. Where results are not published, mark them unavailable; do not invent observations. An authorized maintainer may verify the corrected control locally while preserving legitimate behavior. No live-target activity is authorized or execution results claimed here.

## References

- Documented case: CVE-2025-29628 — https://www.cve.org/CVERecord?id=CVE-2025-29628
- Case classification or supporting source: https://nvd.nist.gov/vuln/detail/CVE-2025-29628
- Primary expert-maintained reference: NIST technical catalog: Device Identification — https://pages.nist.gov/IoT-Device-Cybersecurity-Requirement-Catalogs/technical/identity/ (accessed 2026-12-12; verify applicable edition/revision at review).
- Parent domain: `zs.ref.vuln.iot`.
- Review record: independent reviewer not assigned; public case provenance is recorded. Independent technical evaluation of the full playbook remains outstanding.
