---
id: zs.ref.postex.governance
name: post-exploitation-governance
version: 0.1.0
canonical_source: true
---

# Access Governance

This reference describes roles and lifecycle only. It contains no technical persistence
guidance.

## Roles

| Role | Responsibility |
|---|---|
| Approver | Grants or denies continued access in writing |
| Operator | Acts only inside the granted objective and time window |
| Cleanup owner | Verifies and records removal after the session (P08) |
| Client contact | Receives status, stop events, and cleanup confirmation |

## Lifecycle

```
request -> authorization decision -> planned -> active (time-boxed) -> ended -> cleaned
```

A session that is never authorized remains `planned` and records why it was not performed.

## Record fields

- `id`, `target_ref`, `objective`
- `started_at`, `expires_at`
- `status`: `planned`, `active`, `ended`, or `cleaned`
- `cleanup_owner`, optional `cleanup_ref` from P08
- optional `approver_ref`, `notes`

## Audit trail

- Keep timestamps for start, stop, and handoff.
- Record material actions at a level the client can review.
- Do not store credentials, tokens, or personal data in the record.
- Keep the record alongside the finding so scope and cleanup are verifiable.

## Handoff rules

P07 ends at `ended` or `cleaned`. Cleanup execution and verification belong to P08;
finding submission belongs to P09 and P10. Never mark `cleaned` without a `cleanup_ref`.
