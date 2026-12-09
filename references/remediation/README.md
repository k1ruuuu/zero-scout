# Remediation Notes

Remediation is tied to root cause, not to the symptom used in the PoC.

## Structure

- State the invariant that must hold after the fix.
- Name the control that enforces it.
- Identify every place the control must be applied (shared helper vs per-route).
- Describe a regression check that would fail if the control regresses.

Do not recommend suppressing scanner output or hiding errors as a fix.

## Remediation workflow

Start with the violated invariant and owner-approved access policy. Identify the control responsible and its deployment boundary, then choose a fix that prevents the underlying defect across related code paths. Distinguish immediate containment, permanent correction, and verification. Record change owner, priority, affected version, compatibility tradeoffs, rollback plan and residual risk.

| Control family | Preferred correction | Regression evidence |
|---|---|---|
| Authorization | Central policy and resource ownership enforcement | Synthetic allow/deny matrix including tenant boundaries |
| Authentication | Defined lifecycle, secure credentials, revocation and step-up policy | Local state-transition tests with fixed clock |
| Injection and parsing | Data/code separation, schema validation, safe parser and output encoding | Local valid/invalid fixture assertions |
| Business invariants | Server-owned authoritative state and atomic transaction enforcement | Final-state assertions with synthetic records |
| Cryptography | Approved primitive and key lifecycle | Library vectors and local rejection tests |
| Cloud and supply chain | Narrow effective access, immutable build inputs and provenance | Owner policy snapshots and approved release checks |

## Acceptance criteria

A remediation is accepted when the responsible owner approves the change, the relevant regression checks pass, intended functionality still works, deployment evidence identifies the corrected version, and any remaining uncertainty is documented. A configuration change in a development branch is not proof that production is fixed. If a stateful migration is necessary, plan backup and reversible rollout with the owner.

## References

[OWASP ASVS 5.0.0](https://asvs.owasp.org/downloads/) and [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/).
