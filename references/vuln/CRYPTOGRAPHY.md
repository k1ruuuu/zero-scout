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

Cryptographic hashing produces a digest, not origin authentication; encryption provides confidentiality under its security assumptions; signatures and MACs authenticate data under their respective trust models; KDFs derive keys; AEAD provides confidentiality and authenticity for covered data under algorithm-specific requirements. Some algorithms require nonce uniqueness, not randomness.

### Cryptographic control selection

Hashing, encryption, message authentication and digital signatures serve different purposes. A password verifier should use a suitable password KDF with unique salt and configured cost, not reversible encryption or a general-purpose fast hash. Authenticated encryption protects confidentiality and integrity under the primitive's key and nonce requirements; uniqueness and unpredictability are not interchangeable. Use established libraries and algorithm-specific requirements, never invent a cipher or token format.

Key management includes generation, storage, access control, rotation, retirement and recovery. Document key purpose and separation, trust anchors and certificate hostname verification. The presence of an algorithm name in a package is not evidence of its insecure use. Token claims and signature policy must be evaluated under the actual protocol; a decoded token alone is not proof of acceptance.

Use approved library test vectors and synthetic keys in local unit tests. Assert rejection of invalid authentication tags, expired credentials where required by the protocol, and incorrect trust context. Keep raw keys, plaintext and production token material outside evidence records.

### Select the correct primitive and trust context

A collision-resistant digest identifies data with probabilistic uniqueness; it does not authenticate a message without an appropriate trust mechanism. A MAC authenticates data using a shared secret, while a digital signature supports verification with a public key under a defined trust model. Encryption provides confidentiality; authenticated encryption additionally protects integrity of covered data. Password verification has different cost and storage requirements from key derivation for an encryption protocol.

Nonce requirements are algorithm-specific. Some authenticated-encryption constructions require uniqueness under a key; others impose unpredictability or additional constraints. Key/nonce lifecycle must be considered across processes, restarts and deployments. Additional authenticated data can bind metadata to ciphertext, but it is not automatically confidential. Prefer reviewed protocol libraries and documented algorithm profiles instead of composing primitives independently.

Key custody includes generation, permitted operations, storage, rotation, versioning, backup and destruction. Separate key purpose and environment; a key identifier is not a secret. A certificate trust decision includes identity and validation policy, not simply whether bytes can be decrypted. A token format can be cryptographically valid yet unacceptable for a particular application context.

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

### Cryptographic verification matrix

| Purpose | Control | Owner evidence | Offline regression |
|---|---|---|---|
| Password verification | Suitable password KDF with documented policy | Configuration and migration design | Synthetic valid/invalid credential behavior |
| Data encryption | Approved authenticated encryption and nonce policy | Library profile and key lifecycle | Published library vectors and local integrity checks |
| Message authenticity | Appropriate MAC/signature with context binding | Verification policy and key ownership | Wrong synthetic trust context rejected |
| Token validation | Explicit expected algorithm and claims | Protocol contract and library settings | Local verification outcomes for synthetic fixtures |
| Transport identity | Trusted anchors and intended service identity | TLS policy and certificate lifecycle | Local trust-policy tests |
| Key management | Scoped key operations, rotation and retirement | Key metadata without key material | Rotation/retirement behavior with mock key provider |

Do not implement production cryptography in review fixtures. Use vetted libraries, published vectors and mock key management. Record exact version and policy; a test passing in a mock does not certify a deployment.

## Evidence Requirements

Show the decoded claim structure, the manipulated value and the server's observed decision.
A decoded token alone is not proof.

### Control-assurance interpretation

A token rejected by one service does not establish the key and claims policy of another. Keep algorithm-specific requirements, trust context and actual enforcement distinct. Use owner-supplied library verification records and synthetic trust-policy cases rather than modifying protected credentials. See zs.ref.controls.lifecycle and `zs.ref.controls.evidence`. These references do not authorize overcoming protections. In legacy lookup tables, a kill criterion is only valid with independent evidence of the assessed hypothesis; a blocked or identical response alone is inconclusive.

## False Positive

An opaque session credential with server-enforced lifetime when its protocol does not require an expiry claim; the same nonce under different independent keys where the primitive permits it; a self-signed certificate explicitly trusted under the approved lab policy. Repetition under a key that requires nonce uniqueness is not harmless.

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

### Impact and uncertainty

A local report showing a repeated nonce is not enough to quantify confidentiality impact without knowing the primitive, key context and operation. Likewise, a visible public key is not a leaked secret. If deployment configuration or key lifecycle is absent, describe the uncertainty and request non-secret owner evidence. Corrections may require a versioned migration, re-encryption, retirement of old keys and rollback planning. Verify compatibility without preserving an unsafe fallback.

Reference: [RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html), [NIST SP 800-63B-4](https://csrc.nist.gov/pubs/sp/800/63/B/4/final) for authentication-specific requirements and [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/) for implementation guidance.

## References

For GCM-specific key/IV requirements consult [NIST SP 800-38D](https://csrc.nist.gov/pubs/sp/800/38/d/final) (2007 final edition; consult revision status and applicable requirements).

OWASP ASVS, OWASP Cheat Sheet Series, MITRE CWE.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Weak signature algorithm | Token header with `alg: none` or HS/RS confusion | Authentication: forged token accepted | Decode owned token locally; observe server rejection | Signature verified with expected algorithm |
| Predictable secret | Short or static signing key in authorized source | Authentication: attacker can forge token | Classify key material from pinned source; do not forge live tokens | Key entropy sufficient and secret managed |
| IV or nonce reuse | Repeated nonce in owned test records | Confidentiality/integrity: violation of the primitive-specific nonce contract; impact depends on algorithm and key context | Compare owned ciphertexts only | Nonce unique per encryption; randomness is required only where the primitive demands it |
| Missing expiry or audience | Token without `exp` or `aud` check | Authentication: stale token accepted | Inspect owned token claims and server behavior | Expiry and audience enforced |

A decoded token is observation, not proof. P06 must show that a manipulated token crosses a
boundary; never use another user's token.
