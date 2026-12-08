---
id: zs.ref.vuln.auth-session
name: authentication-session-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Authentication and Session Management Playbook

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Session fixation | Session ID accepted before and after login | Authentication: pre-auth identifier survives privilege change | Use two owned test sessions and compare identifiers | ID regenerated on login |
| Missing invalidation | Old session still valid after logout or password change | Authentication: revoked credential remains usable | Use owned test account and test old session read-only | Server invalidates on every state change |
| Predictable token | Sequential or short token | Authentication: token guessable from owned samples | Inspect structure of owned tokens locally | entropy sufficient; no observable pattern |
| MFA step skip | Post-MFA endpoint reachable pre-MFA | Authentication: state transition bypassed | Navigate with owned test account in pre-MFA state | Middleware blocks consistently |

Never reuse a token or cookie captured from another user. P06 validates any state-changing
proof with the declared PoC tier.
