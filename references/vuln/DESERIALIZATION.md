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
deserialization can instantiate behavior. Only the latter can create code-execution risk.

## Security Model

Serialized input crosses a trust boundary when it originates outside the service. Signing
the bytes proves origin, but does not make an unsafe loader safe.

## Technical Background

Object loaders may invoke constructors, property setters or callbacks. XML parsers may
resolve external entities. Runtime characteristics (language, library version, filters)
determine which structures are dangerous.

## Classification

CL-DESERIALIZATION (CWE-502) and CL-XXE (CWE-611) are separate classes. Use `zs.ref.taxonomy.registry`
and load `zs.ref.vuln.deserialization` for the parser-specific deep dive.

## Root Cause

Allowing attacker-influenced type selection, missing type allowlists, external entity
resolution enabled, or trusting a signature as a substitute for type restriction.

## Preconditions

Authorized source review or inert marker input, pinned library version, and read-only
observation. Command execution proof belongs to P06 tier 3.

## Security Controls

Type allowlists, signed and validated payloads, disabled external entities, parser hardening
and serialization format minimization.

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
- External entity resolving to an owned callback: parser configuration failure.
- Signed cookie with unrestricted loader: signing does not remove the risk.

## Remediation

Replace object serialization with data-only formats, enforce type allowlists and disable
external entity resolution.

## Regression Testing

Replay the inert marker and entity cases after the fix with the pinned library version.

## References

MITRE CWE, OWASP WSTG, OWASP Cheat Sheet Series.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Unsafe object load | `pickle`, `yaml.load`, `unserialize`, `BinaryFormatter` in pinned source | Integrity: attacker-controlled structure reaches loader | Trace entry point and call path with inert marker | Safe loader or signed input only |
| Signed cookie structure | Serialized session payload | Authentication: payload tampering accepted | Decode owned cookie locally; observe rejection on inert change | Type-restricted loader; a signature alone does not remove deserialization risk |
| XML external entity | XML upload or SOAP endpoint | Tenant: external file or URL resolved | Use owned callback with inert content | External entities disabled |

Do not execute commands or read real files to prove impact. Command-execution proof belongs
to P06 tier 3 with separate written sign-off and an isolated target.
