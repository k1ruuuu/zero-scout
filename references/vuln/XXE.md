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

### Advanced mechanism and trust model

XML parsing, schema validation, document transformation and resource resolution may use distinct libraries or configurations. The application's resource policy should be application-owned and restrictive by default. DTDs, external entities, schemas and XInclude are related features but must be assessed according to the actual parser API. Parser errors and external resolution are different observations.

## Classification

CL-XXE, CWE-611. Use the actual observed weakness and do not classify all XML errors as XXE.

## Root Cause

External resource resolution is allowed in a context that accepts untrusted XML, contrary to the application's documented trust policy.

## Preconditions

Review the pinned parser version, owning component, trusted configuration and intended XML contract. P04 is read-only: authorized source/configuration or supplied redacted evidence. P06 controlled-state activity requires explicit written authorization, isolated fixtures, owner review and cleanup; no live exploitation or external resource access is authorized here.

## Security Controls

Disable DTD processing and external entity resolution where not required. Use restrictive resolvers and explicitly managed local schemas for legitimate needs. Apply bounded document sizes and parser resource limits, and keep dependencies supported.

### Advanced control assurance

| Control area | Design invariant and rationale | Defensive verification evidence |
|---|---|---|
| Parser configuration | Disable external resolution and unnecessary DTD features for untrusted documents; use a supported parser and explicit secure configuration. | Review effective parser settings and local tests using a mocked resolver, not real files or network requests. |
| Schema validation | Use application-managed schemas and bounded validation; schema imports or external resources must follow explicit policy. | Review owner-approved local schema inventory and resolver policy. |
| Transformation and secondary parsing | Different processing stages may use different parsers; centralize restrictive configuration across stages. | Review component inventory and local unit tests for each configured parser instance. |
| Resource limits | Set documented input size and complexity constraints independently of external resolution controls. | Review bounded local unit tests; no resource exhaustion or live traffic. |
| Version and dependency policy | Defaults may change with library or runtime version; record effective configuration instead of assuming safe defaults. | Review pinned dependency and owner-provided deployment config. |
| Evidence and impact | A permissive configuration can be a control concern, but unintended resource disclosure requires appropriate evidence. | Use synthetic resolver assertions and owner-reviewed deployment records without retrieving sensitive resources. |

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

### Worked assurance case

A local XML processing fixture accepts a normal document and records a denied request to its mocked resource resolver. This demonstrates the configured resolver policy for that fixture. A source excerpt shows a different parser instance but no evidence it is used by the deployed service; record insufficient deployment evidence. A parser error alone does not establish XXE.

**Decision rule:** distinguish a documented control defect, expected behavior, insufficient evidence and a confirmed defect in a synthetic fixture. Never infer production impact from the fixture alone.

## Remediation

Centralize restrictive parser creation, disable unnecessary XML features, use supported libraries and document explicit exceptions. Replace parser instances that bypass the common configuration.

## Regression Testing

Use offline tests with a mocked resolver and synthetic documents. Assert expected valid input succeeds, denied external resolution remains denied and resource limits are enforced. No outbound traffic or real files are needed.

### Acceptance and regression contract

Preserve positive and negative local controls; record version, policy identifier, fixture provenance, expected result, actual result and remaining coverage gaps. A passing test covers only its stated invariant. P04 remains read-only; changes to real deployments require separate owner authorization and rollback.

## References

[WSTG v4.2](https://wstg.owasp.org/v4.2/) and [ASVS 5.0.0](https://asvs.owasp.org/downloads/) for verification context, plus the parser vendor's version-specific secure configuration documentation.


- [OWASP XML External Entity Prevention](https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html)
- [OWASP XML Security](https://cheatsheetseries.owasp.org/cheatsheets/XML_Security_Cheat_Sheet.html)

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| External entity processing | Owner-supplied XML parser configuration | Resource access violates documented policy | Review effective resolver and offline regression record | Applicable resolver policy and configuration verified; otherwise insufficient evidence |
