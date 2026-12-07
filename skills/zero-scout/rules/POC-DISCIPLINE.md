---
id: zs.rules.poc-discipline
name: poc-discipline
version: 0.2.0
canonical_source: true
applies_to: [zs.core, zs.phase.exploit-validation]
---

# PoC Discipline

## Rule

A PoC is the smallest action that demonstrates a security boundary crossing while
minimizing risk to the target and its users. General bug bounty authorization does not
automatically authorize every validation technique. The exact asset, account context,
technique category, and impact must fit the written rules of engagement.

## PoC risk tiers

### Tier 1: Read-only observation

Examples: comparing responses, checking access boundaries with tester-owned accounts,
and observing metadata without changing server state.

Requirements:
- Current written authorization covers the target and observation.
- Dedicated test accounts and synthetic data are used.
- Request budget and stop conditions are recorded.

### Tier 2: Controlled state change

Examples: creating or modifying a disposable record, submitting a harmless marker, or
uploading a benign test file to a dedicated test location.

Requirements:
- The program explicitly permits the relevant state-changing technique.
- The owner provides a designated test account, tenant, or isolated test location.
- The action is reversible, uses synthetic content, and has a named cleanup owner.
- A human operator approves the exact action before execution.
- No other user's data or account is accessed or modified.

### Tier 3: High-impact validation

Examples include validation that could execute code, affect availability, expose sensitive
data, cross a tenant boundary, or trigger financial or external side effects.

Requirements:
- Do not perform Tier 3 validation on a production target by default.
- Require separate written authorization naming the exact technique and target.
- Prefer a local replica, staging environment, or owner-provided isolated sandbox.
- Require human approval, a rollback/stop plan, and a non-sensitive proof objective.
- If isolation or explicit authorization is absent, stop at lower-risk evidence and report
  the limitation. Do not prove impact by harming a real system.

### Tier 4: Prohibited

Never perform destructive data loss, denial of service, persistence, stealth,
anti-forensics, credential theft, exfiltration of real user data, or uncontrolled
financial transactions. Authorization to test a system does not override these limits.

## Not allowed

- Destructive data modification or deletion.
- Denial-of-service testing or uncontrolled resource exhaustion.
- Persistence, stealth, anti-forensics, or concealment.
- Credential theft or access to real users' private data.
- Uncontrolled financial transactions or external side effects.

## Required for every PoC

- Record clean preconditions: asset, test accounts, roles, session state, timestamp.
- Capture a baseline before changing an input.
- Change one relevant variable per test.
- Use synthetic records and harmless unique markers.
- Keep evidence redacted and timestamped under zs.rules.evidence.
- Record authorization reference and approved risk tier.
- Stop immediately when an unexpected user, tenant, or third-party boundary is reached.

## Reproduction standard

Reproduce twice when safe and technically meaningful. If a second run would create risk,
duplicate a side effect, or violate program rules, do not repeat it.
Record the reason and seek owner-approved alternative evidence. Never manufacture
repeatability by modifying evidence or the target outside the approved plan.

## Review standard

A reviewer must be able to recreate safe preconditions, identify the changed variable,
see the boundary crossing, verify technique authorization, and understand cleanup status.
If a requirement is not met, mark validation pending or failed with a reason. Do not
promote it as a confirmed finding.
