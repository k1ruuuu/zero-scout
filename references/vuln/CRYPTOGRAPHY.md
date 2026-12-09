---
id: zs.ref.vuln.crypto
name: cryptography-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Cryptographic Implementation Playbook

## Overview

Cryptographic failures come from using the wrong primitive or violating its contract, not
from a primitive's name. Hashing, encryption, signing, MAC, KDF and authenticated encryption
serve different purposes.

## Security Model

Keys, nonces, signatures and certificates are trust carriers. The boundary is broken when an
actor can forge origin, predict a value, or decrypt content they should not read.

## Technical Background

Hashing is one-way integrity comparison; encryption provides confidentiality; signing proves
origin; MAC authenticates with a shared key; KDF derives keys; AEAD binds ciphertext to
integrity. Some algorithms require nonce uniqueness, not randomness.

### Cryptographic control selection

Hashing, encryption, message authentication and digital signatures serve different purposes. A password verifier should use a suitable password KDF with unique salt and configured cost, not reversible encryption or a general-purpose fast hash. Authenticated encryption protects confidentiality and integrity under the primitive's key and nonce requirements; uniqueness and unpredictability are not interchangeable. Use established libraries and algorithm-specific requirements, never invent a cipher or token format.

Key management includes generation, storage, access control, rotation, retirement and recovery. Document key purpose and separation, trust anchors and certificate hostname verification. The presence of an algorithm name in a package is not evidence of its insecure use. Token claims and signature policy must be evaluated under the actual protocol; a decoded token alone is not proof of acceptance.

Use approved library test vectors and synthetic keys in local unit tests. Assert rejection of invalid authentication tags, expired credentials where required by the protocol, and incorrect trust context. Keep raw keys, plaintext and production token material outside evidence records.

## Classification

CL-CRYPTO in `zs.ref.taxonomy.registry` (CWE-327, CWE-330, CWE-347) and CL-AUTH-SESSION for
token lifecycle failures.

## Root Cause

Algorithm confusion, weak randomness, nonce reuse, missing expiry/audience checks, poor key
lifecycle and misplaced certificate trust.

## Preconditions

Owned tokens or ciphertexts, pinned source or configuration, and authorization for local
decoding. Never forge a live token against another user.

**Phase boundary:** P04 is read-only and limited to authorized source/configuration review or already supplied redacted observations. State-changing checks, if required, are P06 only, with explicit written authorization, isolation, owner review and cleanup obligations. No live exploitation, credential reuse, real user data or destructive activity is authorized by this playbook.

## Security Controls

Algorithm allowlists, authenticated encryption, unique nonces per primitive rules, secure
randomness, key rotation, expiry/audience validation and a managed certificate chain.

## Evidence Requirements

Show the decoded claim structure, the manipulated value and the server's observed decision.
A decoded token alone is not proof.

## False Positive

A token without an expiry that is invalidated server-side; a repeated nonce in a primitive
that only requires uniqueness and is unique in practice; a self-signed cert in a lab.

## False Negative

Signature verification may occur at a gateway; key material may be rotated; a MAC may cover
only part of the payload.

## Impact Analysis

State which identity or data was exposed or forged and for how long the key or token remained valid.

## Lab Case Studies

- Token with `alg: none` rejected by server: control holds, no finding.
- Reused nonce with AEAD in owned records: confidentiality failure candidate.
- Expired token still accepted for an owned account: lifecycle failure.

## Remediation

Replace the primitive or its usage, rotate keys, enforce algorithm and claim checks centrally.

## Regression Testing

Replay the token and nonce cases after the fix, including gateway-level verification.

## References

OWASP ASVS, OWASP Cheat Sheet Series, MITRE CWE.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Weak signature algorithm | Token header with `alg: none` or HS/RS confusion | Authentication: forged token accepted | Decode owned token locally; observe server rejection | Signature verified with expected algorithm |
| Predictable secret | Short or static signing key in authorized source | Authentication: attacker can forge token | Classify key material from pinned source; do not forge live tokens | Key entropy sufficient and secret managed |
| IV or nonce reuse | Repeated nonce in owned test records | Confidentiality/integrity: deterministic ciphertext reveals structure | Compare owned ciphertexts only | Nonce unique per encryption; randomness is required only where the primitive demands it |
| Missing expiry or audience | Token without `exp` or `aud` check | Authentication: stale token accepted | Inspect owned token claims and server behavior | Expiry and audience enforced |

A decoded token is observation, not proof. P06 must show that a manipulated token crosses a
boundary; never use another user's token.
