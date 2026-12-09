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

### Advanced mechanism and trust model

Start from the security property, adversary model, data lifetime and key trust domain. Encryption, authentication, signatures, hashes and password KDFs are not substitutes for one another. A cryptographic primitive can be appropriate while its protocol use, key policy or lifecycle is not. Avoid custom cryptography and use well-reviewed libraries with documented version-specific behavior.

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

### Advanced control assurance

| Control area | Design invariant and rationale | Defensive verification evidence |
|---|---|---|
| Authenticated encryption | Use an approved authenticated mode with algorithm-specific key/nonce requirements; authenticate associated metadata where appropriate. | Review library choice and synthetic library test vectors; assert invalid authentication is rejected locally. |
| Hashing and password storage | General hashes support integrity-related use cases; password verification needs a suitable salted password KDF and configurable cost. | Review algorithm policy and synthetic password-verifier tests; no production hashes. |
| Key lifecycle | Separate purposes and identities; define generation, storage, rotation, revocation, recovery and destruction policy. | Review key-management metadata and mocked lifecycle tests without collecting key material. |
| Signature and token policy | Verify expected algorithm, issuer, audience and relevant protocol context; encoding is not signing and signing is not confidentiality. | Use library test vectors and mock identity-provider assertions; review rejection policy. |
| Randomness and nonce requirements | Select cryptographic randomness where unpredictability is required and enforce nonce uniqueness or other requirements specified by the primitive. | Inspect design and synthetic generation records; a small sample does not establish entropy. |
| Transport trust | Certificate chain, endpoint identity, time validity and protocol policy are distinct; pinning depends on lifecycle and threat model. | Review configured trust anchors and local mocked certificate validation tests. |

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

### Worked assurance case

A test vector uses a counter as a nonce for a primitive that requires uniqueness, with key rotation and counter-state persistence documented. Determinism alone is not a flaw. If uniqueness across restart is not evidenced, mark the claim insufficient rather than declaring safe or vulnerable. Do not infer key strength from an identifier or encrypted output length.

**Decision rule:** distinguish a documented control defect, expected behavior, insufficient evidence and a confirmed defect in a synthetic fixture. Never infer production impact from the fixture alone.

## Remediation

Replace the primitive or its usage, rotate keys, enforce algorithm and claim checks centrally.

## Regression Testing

Replay the token and nonce cases after the fix, including gateway-level verification.

### Acceptance and regression contract

Preserve positive and negative local controls; record version, policy identifier, fixture provenance, expected result, actual result and remaining coverage gaps. A passing test covers only its stated invariant. P04 remains read-only; changes to real deployments require separate owner authorization and rollback.

## References

[RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) for JWT BCP; [ASVS 5.0.0](https://asvs.owasp.org/downloads/) for application verification. Algorithm-specific requirements must come from the actual primitive/library specifications.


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
