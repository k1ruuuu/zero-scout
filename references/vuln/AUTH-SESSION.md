---
id: zs.ref.vuln.auth-session
name: authentication-session-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Authentication and Session Management Playbook

## Overview

Authentication and session findings break the promise that identity is proven and that a
verified identity remains valid only for its intended lifetime.

## Security Model

Model states explicitly: anonymous, partially authenticated (pre-MFA), fully authenticated,
revoked and expired. A boundary crossing is a transition that skips a required state.

## Technical Background

Sessions are issued, refreshed, invalidated and expired across browser cookies, tokens,
password recovery and federated providers. OAuth/OIDC, SSO, WebAuthn and refresh tokens
each add a state machine; cookie attributes and privilege changes affect all of them.

## Classification

Use CL-AUTH-SESSION in `zs.ref.taxonomy.registry` (CWE-384, CWE-613, CWE-287) and the
account-lifecycle classes from the taxonomy when recovery or provisioning is involved.

## Root Cause

Trusting client state for authentication level, failing to revoke on logout/password change,
weak recovery tokens, or missing step-up for privilege changes.

## Preconditions

Owned accounts A and B, clean sessions, authorization_ref, and knowledge of the expected
state transitions. Never reuse another user's token.

## Security Controls

Session ID regeneration on login, server-side revocation, expiry and audience checks,
Secure/HttpOnly/SameSite cookies, rate-limited recovery, MFA step-up, and refresh-token
rotation with reuse detection.

## Evidence Requirements

Show both sides of the state comparison: identifier before/after login, old session after
logout, or pre-MFA request to a post-MFA endpoint.

## False Positive

A cookie without SameSite but with a server-side CSRF token; a long session with enforced
server expiry; MFA skipped for a genuinely public route.

## False Negative

Revocation may be lazy; refresh-token reuse detection may trigger only on the second use;
recovery tokens may expire at the email layer.

## Impact Analysis

State which identity was gained or retained and for how long. Quantify affected roles and
whether privilege changed.

## Lab Case Studies

- Session ID unchanged after login in two owned accounts: fixation candidate.
- Old session still reads profile after logout: missing invalidation.
- Post-MFA endpoint reachable with pre-MFA session: state skip.

## Remediation

Regenerate identifiers, keep server-side session state, invalidate on every revoke event,
and enforce step-up at the endpoint.

## Regression Testing

Repeat each transition after the fix, including logout, password change, refresh reuse and
privilege elevation.

## References

OWASP ASVS, OWASP Cheat Sheet Series, MITRE CWE; `zs.ref.foundations.invariants`.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Session fixation | Session ID accepted before and after login | Authentication: pre-auth identifier survives privilege change | Use two owned test sessions and compare identifiers | ID regenerated on login |
| Missing invalidation | Old session still valid after logout or password change | Authentication: revoked credential remains usable | Use owned test account and test old session read-only | Server invalidates on every state change |
| Predictable token | Sequential or short token | Authentication: token guessable from owned samples | Inspect structure of owned tokens locally | entropy sufficient; no observable pattern |
| MFA step skip | Post-MFA endpoint reachable pre-MFA | Authentication: state transition bypassed | Navigate with owned test account in pre-MFA state | Middleware blocks consistently |

Never reuse a token or cookie captured from another user. P06 validates any state-changing
proof with the declared PoC tier.
