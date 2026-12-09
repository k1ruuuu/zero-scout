---
id: zs.ref.vuln.deserialization
name: deserialization-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Deserialization Playbook

## Overview

Data parsing and object deserialization are different operations. Parsing yields data;
deserialization can instantiate behavior. Both parsing and object reconstruction can have security implications; their mechanisms differ.

## Security Model

Serialized input crosses a trust boundary when it originates outside the service. Signing
the bytes proves origin, but does not make an unsafe loader safe.

## Technical Background

Object loaders may invoke constructors, property setters or callbacks. XML parsers may
resolve external entities. Runtime characteristics (language, library version, filters)
determine which structures are dangerous.

### Data-only formats and runtime behavior

Parsing can itself have security risks, even when no object is instantiated. Object deserialization introduces additional risks when a runtime accepts behavior-bearing types or invokes lifecycle callbacks. Prefer a data-only representation with explicit schema, bounded depth and size, and application-owned construction of domain objects. Restrict polymorphic type selection; a signature authenticates bytes within the limits of key trust, but it does not establish that arbitrary object graphs are safe.

In Python avoid untrusted pickle and use safe data loaders; in PHP prefer JSON and explicit mapping to domain objects; in Java avoid accepting native serialized objects from untrusted sources; in .NET prefer modern data serializers and avoid obsolete unrestricted object serializers. Check the library and runtime version, not the function name alone. Separate XML parser configuration from object deserialization; XML-specific controls live in the dedicated XXE reference.

For remediation, migrate data formats with explicit compatibility handling; avoid silently falling back to unsafe legacy loading when the new format is rejected. Add local regression tests for accepted valid data, rejected unknown types and bounded malformed inputs without executing commands or accessing external resources. See [OWASP Deserialization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Deserialization_Cheat_Sheet).

### Advanced mechanism and trust model

Distinguish wire syntax, parsed data, domain mapping and runtime object reconstruction. A data-only format can still create unsafe behavior through application logic, but arbitrary type reconstruction increases trust in serialized inputs. Integrity signatures authenticate bytes under a key policy; they do not authorize object behavior. Review runtime and dependency versions because defaults vary.

## Classification

CL-DESERIALIZATION (CWE-502) and CL-XXE (CWE-611) are separate classes. Use `zs.ref.taxonomy.registry`
and use `zs.ref.vuln.xxe` for parser-specific guidance.

## Root Cause

Allowing attacker-influenced type selection, missing type allowlists, external entity
resolution enabled, or trusting a signature as a substitute for type restriction.

## Preconditions

Authorized source review or inert marker input, pinned library version, and read-only
observation. Command execution proof belongs to P06 tier 3.

**Phase boundary:** P04 is read-only and limited to authorized source/configuration review or already supplied redacted observations. State-changing checks, if required, are P06 only, with explicit written authorization, isolation, owner review and cleanup obligations. No live exploitation, credential reuse, real user data or destructive activity is authorized by this playbook.

## Security Controls

Type allowlists, signed and validated payloads, disabled external entities, parser hardening
and serialization format minimization.

### Advanced control assurance

| Control area | Design invariant and rationale | Defensive verification evidence |
|---|---|---|
| Data contract | Use explicit schema and typed domain construction from validated primitive data. | Review accepted/rejected local fixture shapes and migration policy. |
| Native object formats | Avoid accepting untrusted behavior-bearing native serialization formats. If legacy format cannot be removed, document strict trust boundary and type policy. | Review the owner's migration plan and local tests for permitted data-only representations. |
| Polymorphic types | Type selection belongs to an application-owned allowlist with documented semantics. | Review configuration and local tests rejecting unsupported type labels without behavior execution. |
| Integrity and replay | Signing is not authorization or structural validation. Define intended trust, lifetime and message binding independently. | Review synthetic verification results and schema validation records using test keys only. |
| Resource bounds | Bound document size, depth and collection lengths based on contract. | Review bounded local parser tests; no resource exhaustion attempts. |
| Version and fallback | Do not silently fall back to a legacy unsafe loader after modern parsing fails; ensure all supported entry paths share the policy. | Review pinned versions and local regression fixtures across intended compatibility paths. |

## Evidence Requirements

Trace entry point → parser → sink with an inert marker, record library version, and show the
response difference. Avoid reading real files or executing commands to prove the class.

## False Positive

A safe parser with a type allowlist; a signed payload that is still type-restricted; an XML
parser with external entities disabled.

## False Negative

Gadget behavior may depend on a library only loaded in production; filters may be applied in
a wrapper outside the searched file.

## Impact Analysis

State which object or external resource could be influenced and what server behavior changed.
Separate parser configuration findings from object-injection findings.

## Lab Case Studies

- Inert marker deserialized into an owned test object: type influence observed.
- Signed cookie with unrestricted loader: signing does not remove the risk.

### Worked assurance case

A mock signed settings document has a valid signature but fails a documented allowed-field schema. The correct behavior is rejection, demonstrating that signature verification and structure policy are independent. A saved source excerpt from an inactive migration utility does not by itself prove deployed exposure.

**Decision rule:** distinguish a documented control defect, expected behavior, insufficient evidence and a confirmed defect in a synthetic fixture. Never infer production impact from the fixture alone.

## Remediation

Replace object serialization with data-only formats and enforce a restrictive schema. For XML, consult `zs.ref.vuln.xxe`.

## Regression Testing

Replay the inert marker and entity cases after the fix with the pinned library version.

### Acceptance and regression contract

Preserve positive and negative local controls; record version, policy identifier, fixture provenance, expected result, actual result and remaining coverage gaps. A passing test covers only its stated invariant. P04 remains read-only; changes to real deployments require separate owner authorization and rollback.

## References

[ASVS 5.0.0](https://asvs.owasp.org/downloads/), [WSTG v4.2](https://wstg.owasp.org/v4.2/); XML resource resolution is separately covered by `zs.ref.vuln.xxe`.


MITRE CWE, OWASP WSTG, OWASP Cheat Sheet Series.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Unsafe object load | `pickle`, `yaml.load`, `unserialize`, `BinaryFormatter` in pinned source | Integrity: attacker-controlled structure reaches loader | Trace entry point and call path with inert marker | Data-only loader or restrictive type policy verified; signature alone does not remove deserialization risk |
| Signed cookie structure | Serialized session payload | Authentication: payload tampering accepted | Decode owned cookie locally; observe rejection on inert change | Type-restricted loader; a signature alone does not remove deserialization risk |

Do not execute commands or read real files to prove impact. Command-execution proof belongs
to P06 tier 3 with separate written sign-off and an isolated target.
