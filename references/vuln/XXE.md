---
id: zs.ref.vuln.xxe
name: xml-parser-security
version: 0.1.0
canonical_source: true
domain: web
---

# XML External Entity Processing

## Overview

XML external entity processing is a parser trust issue. It differs from unsafe native object reconstruction and template interpretation.

## Security Model

The application owns the XML parser configuration and permitted resource resolver. Untrusted documents must not choose external resources beyond explicitly intended policy.

## Technical Background

XML supports document type definitions and entity references; libraries vary in whether they resolve external resources and support schema or XInclude processing. Safe configuration depends on the exact API, parser version and effective resolver. XML parsing can also consume resources; availability controls are separate from external-resource policy.

## Classification

CL-XXE, CWE-611. Use the actual observed weakness and do not classify all XML errors as XXE.

## Root Cause

External resource resolution is allowed in a context that accepts untrusted XML, contrary to the application's documented trust policy.

## Preconditions

Review the pinned parser version, owning component, trusted configuration and intended XML contract. P04 is read-only: authorized source/configuration or supplied redacted evidence. P06 controlled-state activity requires explicit written authorization, isolated fixtures, owner review and cleanup; no live exploitation or external resource access is authorized here.

## Security Controls

Disable DTD processing and external entity resolution where not required. Use restrictive resolvers and explicitly managed local schemas for legitimate needs. Apply bounded document sizes and parser resource limits, and keep dependencies supported.

## Evidence Requirements

Record effective parser settings, version, intended resource policy and local synthetic regression output. A parser error or XML support alone is not a finding. A source configuration defect does not establish real deployment impact without deployment evidence.

## False Positive

The parser configuration is reviewed in a development-only path, or the effective resolver disallows external resources despite a permissive setting elsewhere.

## False Negative

A reviewed setting may not cover every parser instance or schema-validation path. Record unreviewed configurations as uncertainty, not a proven safe outcome.

## Impact Analysis

Describe the unintended resource access and confidentiality, integrity or availability consequence supported by owner-supplied evidence. Do not retrieve sensitive files or credentials to establish impact.

## Lab Case Studies

A synthetic XML service has an owner-defined policy that prohibits external resolution. A local unit test checks the configured resolver denies external references and accepts a normal document. If the active configuration cannot be established, classify deployment applicability as insufficient evidence.

## Remediation

Centralize restrictive parser creation, disable unnecessary XML features, use supported libraries and document explicit exceptions. Replace parser instances that bypass the common configuration.

## Regression Testing

Use offline tests with a mocked resolver and synthetic documents. Assert expected valid input succeeds, denied external resolution remains denied and resource limits are enforced. No outbound traffic or real files are needed.

## References

- [OWASP XML External Entity Prevention](https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html)
- [OWASP XML Security](https://cheatsheetseries.owasp.org/cheatsheets/XML_Security_Cheat_Sheet.html)

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| External entity processing | Owner-supplied XML parser configuration | Resource access violates documented policy | Review effective resolver and offline regression record | Applicable resolver policy and configuration verified; otherwise insufficient evidence |
