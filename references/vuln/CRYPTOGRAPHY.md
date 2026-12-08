---
id: zs.ref.vuln.crypto
name: cryptography-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Cryptographic Implementation Playbook

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Weak signature algorithm | Token header with `alg: none` or HS/RS confusion | Authentication: forged token accepted | Decode owned token locally; observe server rejection | Signature verified with expected algorithm |
| Predictable secret | Short or static signing key in authorized source | Authentication: attacker can forge token | Classify key material from pinned source; do not forge live tokens | Key entropy sufficient and secret managed |
| IV or nonce reuse | Repeated nonce in owned test records | Confidentiality/integrity: deterministic ciphertext reveals structure | Compare owned ciphertexts only | Nonce unique per encryption; randomness is required only where the primitive demands it |
| Missing expiry or audience | Token without `exp` or `aud` check | Authentication: stale token accepted | Inspect owned token claims and server behavior | Expiry and audience enforced |

A decoded token is observation, not proof. P06 must show that a manipulated token crosses a
boundary; never use another user's token.
