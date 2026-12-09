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

### XML trust contracts

An XML document can be well-formed without satisfying the application's schema or security policy. Parsing, validation, transformation and inclusion may involve separate libraries and resource-resolution settings. DTD, entity resolution, schema imports and XInclude are different features; restrictive configuration for one parser instance does not automatically apply to another component.

For services that do not require external resources, prefer a parser configuration that disables unnecessary document features and uses a resolver that denies external access. Where a legitimate schema or transformation requires references, define approved local resources and explicit resolution policy. Resource bounds are separate from external access and should cover document size and implementation-supported limits. The owner should identify the exact parser API and version rather than assume defaults.

A parser may be used in a local import utility, a web service, a message processor or a document transformation pipeline. Document which configuration is effective in each context. XML support is not itself a vulnerability, and a parse exception does not prove that a resource was accessed.

## Classification

CL-XXE, CWE-611. Use the actual observed weakness and do not classify all XML errors as XXE.

## Root Cause

External resource resolution is allowed in a context that accepts untrusted XML, contrary to the application's documented trust policy.

## Preconditions

Review the pinned parser version, owning component, trusted configuration and intended XML contract. P04 is read-only: authorized source/configuration or supplied redacted evidence. P06 controlled-state activity requires explicit written authorization, isolated fixtures, owner review and cleanup; no live exploitation or external resource access is authorized here.

## Security Controls

Disable DTD processing and external entity resolution where not required. Use restrictive resolvers and explicitly managed local schemas for legitimate needs. Apply bounded document sizes and parser resource limits, and keep dependencies supported.

### Parser control matrix

| Component | Expected control | Owner evidence | Offline regression |
|---|---|---|---|
| Document parser | Unnecessary DTD and external resolution disabled | Effective parser factory configuration | Mock resolver receives no prohibited requests |
| Schema validation | Approved local schemas and explicit resolver | Schema provenance and validation policy | Valid fixture accepted; unavailable external dependency rejected |
| Transformation | Controlled resource resolution | Transformation configuration | Local synthetic resource policy enforced |
| Inclusion | Explicitly required and constrained features | Feature settings | Unsupported include rejected |
| Resource handling | Bounded processing according to policy | Parser limits and service contract | Local bounded-input unit tests |

Use a mocked resolver and synthetic resources only. Do not read actual files, internal metadata, credentials or contact external endpoints. Evidence of a mock's decision supports the tested configuration, not necessarily the production deployment.

## Evidence Requirements

Record effective parser settings, version, intended resource policy and local synthetic regression output. A parser error or XML support alone is not a finding. A source configuration defect does not establish real deployment impact without deployment evidence.

### Control-assurance interpretation

A denied resource resolution can establish a bounded resolver outcome, not coverage of every XML-processing component. Evaluate document parsing, schema validation and transformation with separate owner-provided configuration and local regression artifacts. See zs.ref.controls.interpretation and `zs.ref.controls.evidence`. These references do not authorize overcoming protections. In legacy lookup tables, a kill criterion is only valid with independent evidence of the assessed hypothesis; a blocked or identical response alone is inconclusive.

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

### Case interpretation

A fictitious XML import service requires a local schema but forbids network resolution. The owner provides a unit report demonstrating accepted valid local documents and rejection of unsupported resource requests. This supports the local control for the tested parser instance. A second transformation component has no supplied configuration: record missing coverage rather than extending the first result to it. Remediation should centralize restrictive settings and inventory all XML-consuming components, then validate legitimate documents still work.

Reference: [OWASP XML External Entity Prevention](https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html) and [MITRE CWE-611](https://cwe.mitre.org/data/definitions/611.html).

## References

- [OWASP XML External Entity Prevention](https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html)
- [OWASP XML Security](https://cheatsheetseries.owasp.org/cheatsheets/XML_Security_Cheat_Sheet.html)

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| External entity processing | Owner-supplied XML parser configuration | Resource access violates documented policy | Review effective resolver and offline regression record | Applicable resolver policy and configuration verified; otherwise insufficient evidence |
