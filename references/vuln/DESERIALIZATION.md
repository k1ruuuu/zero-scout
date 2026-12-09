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

### Serialization contracts and runtime semantics

A data-only representation should describe permitted fields and values; application code should decide how to construct domain objects. Native object serialization may include type identity, object graph semantics and runtime behavior. Polymorphic data binding can be legitimate when the accepted types are explicit and appropriate to the application. Prefer a restrictive schema with versioned compatibility and bounded size/depth; validate the resulting domain invariants after parsing.

Distinguish authenticity of serialized bytes from safety of their interpretation. A valid signature establishes a property under a particular key and verification policy; it does not make a loader safe, establish all producer behavior or guarantee appropriate domain state. A safe data format does not automatically prevent resource exhaustion or application-level logic defects.

Language-specific considerations differ: Python data-only loaders and native object reconstruction are distinct; Java native serialization and explicit DTO binding have different trust models; .NET serializer behavior depends on library configuration and supported runtime; PHP native object handling differs from explicit JSON mapping. Evaluate the exact supported API and effective configuration. XML external resolution belongs to the dedicated XML playbook.

## Classification

CL-DESERIALIZATION (CWE-502) and CL-XXE (CWE-611) are separate classes. Use `zs.ref.taxonomy.registry`
and use `zs.ref.vuln.xxe` for parser-specific guidance.

## Root Cause

Unrestricted reconstruction of objects from untrusted data, unsafe permitted types, inadequate domain validation or trusting authenticity as a substitute for safe interpretation. XML external resolution is a separate mechanism covered in `zs.ref.vuln.xxe`.

## Preconditions

Authorized source review or inert marker input, pinned library version, and read-only
observation. Command execution proof belongs to P06 tier 3.

**Phase boundary:** P04 is read-only and limited to authorized source/configuration review or already supplied redacted observations. State-changing checks, if required, are P06 only, with explicit written authorization, isolation, owner review and cleanup obligations. No live exploitation, credential reuse, real user data or destructive activity is authorized by this playbook.

## Security Controls

Type allowlists, signed and validated payloads, disabled external entities, parser hardening
and serialization format minimization.

### Defensive serialization matrix

| Control | Expected property | Evidence | Local regression |
|---|---|---|---|
| Format selection | Data-only where feasible | Interface contract | Valid synthetic data accepted |
| Type restriction | Only application-approved types | Serializer settings and schema | Unknown type rejected |
| Shape validation | Required fields and bounded structure | Versioned schema | Invalid shapes rejected |
| Domain validation | Business invariants preserved | Construction policy | Invalid domain state not accepted |
| Integrity/authenticity | Verified where required by protocol | Key policy and trust design | Synthetic integrity checks |
| Migration | No unsafe compatibility fallback | Versioned format policy | Unsupported legacy format rejected |

A function name in source is insufficient evidence of unsafe behavior; identify its role in a documented interface and configuration. A type restriction must be reviewed against the permitted types, not presumed safe because an allowlist exists.

## Evidence Requirements

Trace entry point → parser → sink with an inert marker, record library version, and show the
response difference. Avoid reading real files or executing commands to prove the class.

### Control-assurance interpretation

An edge rejection and serialized-data authenticity do not establish loader safety. Require the owner's effective loader policy, version and approved domain-type model. Record the scope of synthetic acceptance and rejection results. See zs.ref.controls.interpretation and `zs.ref.controls.evidence`. These references do not authorize overcoming protections. In legacy lookup tables, a kill criterion is only valid with independent evidence of the assessed hypothesis; a blocked or identical response alone is inconclusive.

## False Positive

An independently reviewed data-only mapping with an appropriate restrictive schema and verified domain constraints. A signature or type allowlist alone does not establish safe interpretation.

## False Negative

Gadget behavior may depend on a library only loaded in production; filters may be applied in
a wrapper outside the searched file.

## Impact Analysis

State which object or external resource could be influenced and what server behavior changed.
Separate parser configuration findings from object-injection findings.

## Lab Case Studies

- Inert marker deserialized into an owned test object: type influence observed.
- Signed cookie with unrestricted loader: signing does not remove the risk.

## Remediation

Replace object serialization with data-only formats and enforce a restrictive schema. For XML, consult `zs.ref.vuln.xxe`.

## Regression Testing

Replay the inert marker and entity cases after the fix with the pinned library version.

### Case judgment and fix strategy

An invented service reads a trusted internal configuration format and a separate user-submitted data format. A source inventory shows a native serializer, but does not establish which interface uses it. Keep applicability uncertain until owner-reviewed architecture identifies the relevant input and loader policy. If the untrusted interface uses unrestricted reconstruction contrary to its design, replace it with explicit data mapping, version the migration and keep local tests for legitimate historical data. No executable behavior, external resource retrieval or command execution is needed to assess the corrective control.

Reference: [OWASP Deserialization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Deserialization_Cheat_Sheet.html), plus installed runtime/library documentation.

## References

MITRE CWE, OWASP WSTG, OWASP Cheat Sheet Series.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Unsafe object load | `pickle`, `yaml.load`, `unserialize`, `BinaryFormatter` in pinned source | Integrity: attacker-controlled structure reaches loader | Trace entry point and call path with inert marker | Data-only loader or restrictive type policy verified; signature alone does not remove deserialization risk |
| Signed cookie structure | Serialized session payload | Authentication: payload tampering accepted | Decode owned cookie locally; observe rejection on inert change | Type-restricted loader; a signature alone does not remove deserialization risk |

Do not execute commands or read real files to prove impact. Command-execution proof belongs
to P06 tier 3 with separate written sign-off and an isolated target.
