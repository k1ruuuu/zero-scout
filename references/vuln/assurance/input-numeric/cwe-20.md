---
id: zs.ref.vuln.assurance-cwe-20
name: cwe-20-control-assurance
version: 0.1.0
canonical_source: true
depth_target: 4
review_status: independent-review-pending
---

# Input validation

## Overview

An input contract defines permissible types, lengths, ranges and semantic relationships; accepting a syntactically valid value does not establish semantic validity. This playbook is for defensive review of supplied records and isolated regression fixtures. It does not establish that a system has a vulnerability or authorize testing.

## Security Model

The owner defines the intended boundary and allowed behavior for input validation. The relevant implementation contexts are HTTP form decoder and batch import validator. Protect the resource and its associated policy from unintended access, modification or failure as applicable. Validate a typed representation at the service boundary and enforce business constraints after parsing.

## Technical Background

An input contract defines permissible types, lengths, ranges and semantic relationships; accepting a syntactically valid value does not establish semantic validity.

In HTTP form decoder, identify the component that owns the relevant invariant, the effective configuration used at runtime, and the supported input or state contract. In batch import validator, review the corresponding implementation independently: the enforcement component, lifecycle, representation, and deployment defaults may differ. The relevant control design is: Validate a typed representation at the service boundary and enforce business constraints after parsing. Record the actual software version and deployment profile; a setting from a development environment is not necessarily the effective setting in a release.

Interpretation should distinguish the intended policy, implementation behavior, and observed result. The supplied evidence should identify the relevant component and contain enough context to distinguish a genuine policy violation from expected behavior. Relevant artifacts include schema version, effective validator and accepted/rejected synthetic records. A single successful control assertion is evidence about that particular configuration, not proof of all paths. Record which assumptions remain unverified, including dependency versions, inherited settings, and the scope of the observation. A different implementation may provide the same security property through a different control, so compare the effect rather than merely matching names.

## Classification

Candidate taxonomy reference: CWE-20. Consult the individual MITRE record and its mapping notes before assigning a weakness identifier. This identifier is a topic label, not a finding or a verified mapping.

## Root Cause

An input contract defines permissible types, lengths, ranges and semantic relationships; accepting a syntactically valid value does not establish semantic validity. The responsible design or implementation must be evaluated against its stated policy. Validate a typed representation at the service boundary and enforce business constraints after parsing. Separate the direct cause from secondary symptoms and environmental factors; do not infer causality from a warning alone.

## Preconditions

P04 is read-only: owner-supplied, authorized and redacted source, configuration or review artifacts only. P06 is not authorized by this document. For local regression use a disposable, synthetic fixture with no real credentials, external connections or target interaction. Establish the relevant policy, version and context before evaluating evidence.

## Security Controls

| Control layer | Expected invariant | Evidence | Local regression |
|---|---|---|---|
| HTTP form decoder | Validate a typed representation at the service boundary and enforce business constraints after parsing. | Effective implementation or configuration | Approved behavior remains available |
| batch import validator | Equivalent policy is enforced in this context | Context-specific configuration | Unintended behavior is rejected |
| Policy ownership | Expected behavior is documented by the owner | Versioned policy | Fixture uses the declared policy |
| Failure handling | Failure does not silently violate the invariant | Local error records | Controlled failure preserves the invariant |
| Release assurance | Reviewed control applies to the release | Pinned version and build/configuration provenance | Local regression result is retained |

## Evidence Requirements

Apply `zs.ref.controls.evidence` when interpreting owner-supplied records; unresolved observations are not findings.

Retain schema version, effective validator and accepted/rejected synthetic records. Record the source and version, intended policy, observed behavior, uncertainty and whether the artifacts correspond to the deployed component. Do not collect real secrets. A demonstrated local failure can justify a code or configuration correction without establishing external impact.

## False Positive

A warning about input validation may be misleading if the documented security policy is satisfied by an independently enforced control or the reviewed setting is not active in the relevant release. Verify with the supplied policy and effective configuration.

## False Negative

A passing fixture for HTTP form decoder does not establish coverage in batch import validator. Missing effective configuration or unsupported release variants should be recorded as unknown rather than presumed secure.

## Impact Analysis

Explain the violated invariant and affected asset, then distinguish supported confidentiality, integrity or availability consequences from possible consequences. Do not infer impact on other users or environments from a synthetic fixture.

## Lab Case Studies

Synthetic case (author-created, not a published incident): An inventory import accepts a number outside its declared quantity range; enforce the range without rejecting valid quantities. The local owner compares expected policy with the supplied fixture output. If provenance or policy is missing, the outcome remains insufficient evidence. No external systems are contacted.

## Remediation

Validate a typed representation at the service boundary and enforce business constraints after parsing. Apply the change at the component responsible for the invariant; document legitimate exceptions, migration constraints and ownership. Preserve supported functionality and verify the resulting effective configuration.

## Regression Testing

Use the synthetic case above as a local assertion of the stated invariant. Retain evidence of both supported behavior and controlled rejection; check both implementation contexts if applicable. No payload library, scanning, exploitation, bypass procedure or live target activity is included.

## References

- MITRE CWE 5.0 complete hierarchy: https://cwe.mitre.org/data/definitions/1000.html
- OWASP ASVS 5.0.0: https://asvs.owasp.org/downloads/
- MITRE individual topic record (mapping and applicability require review): https://cwe.mitre.org/data/definitions/20.html

Source family and edition are recorded as a research foundation. Topic-specific claims, mapping suitability, implementation variants and the synthetic case require independent expert review before Level 4 achievement can be claimed. See the repository playbook standard.
