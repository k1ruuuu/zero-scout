---
id: zs.ref.vuln.race
name: race-condition-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Race Condition Playbook

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Double redemption | Coupon, credit, gift card endpoint | Money: single-use value consumed twice | Understand sequence from owned test fixtures | Key or lock present but atomicity and scope still unverified |
| Double approval | Approval or vote endpoint | Integrity: one identity counted twice | Use distinct owned test accounts | Server enforces one action per identity |
| Token reuse race | One-time token endpoint | Authentication: token accepted twice | Inspect token lifecycle in owned account | Token invalidated atomically |

Do not flood endpoints. Any concurrent proof must stay inside the declared request budget
from `zs.ref.enum.rate-limits` and use P06 tier 2 with an `isolation_ref`.
