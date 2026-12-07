---
id: zs.ref.enum.rate-limits
name: rate-limit-discipline
version: 0.1.0
canonical_source: true
---

# Request Budget and Stop Thresholds

Enumeration is bounded work. Define the budget before sending the first request, not after.

## Budget items

- **Time window** — when active observation is permitted.
- **Request count** — maximum requests for the whole job and per asset.
- **Concurrency** — maximum simultaneous requests.
- **Delay** — minimum spacing between requests on the same asset.
- **Scope checkpoints** — points at which ownership is re-verified.

## Stop thresholds

Agree on numeric thresholds before starting:

- Response latency above the agreed multiple of the observed baseline.
- Error rate above the agreed percentage over a short window.
- Any unexpected exposure of real user data or credentials.
- Any sign that the asset is shared with an unauthorized party.

On a threshold breach, stop immediately, record it, and reassess. Do not "retry a few more
times" to finish a job.

## Discipline

- Prefer passive sources when they answer the question.
- Split large inventories into small batches with scope checks between batches.
- Log request counts and timestamps alongside the surface map.
- Never use concurrency to compensate for a missing scope decision.
- A quiet service is not an invitation to increase the rate.

Rules for what may be sent live in `zs.rules.active-safety`; this reference only governs
volume and timing.
