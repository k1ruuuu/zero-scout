---
id: zs.rules.report-quality
name: report-quality
version: 0.1.0
canonical_source: true
applies_to: [zs.core, zs.phase.reporting]
---

# Report Quality

## Rule

A report is a factual record of a demonstrated boundary crossing. Clear, concise prose
with redacted evidence beats long speculation.

## Required

- [ ] `summary` names the security boundary crossed before any technical detail.
- [ ] `impact` states observed facts only, quantified where possible.
- [ ] `reproduction` starts from a clean state and names owned test-account roles.
- [ ] `evidence` lists redacted, timestamped artifacts (`zs.rules.evidence`).
- [ ] `remediation` addresses the root cause, not only a symptom.
- [ ] Confidence is `confirmed` before status is `confirmed` or `submitted`.

## Forbidden

- Speculative phrases such as "could potentially", "might allow", or "in theory".
- Leftover template placeholders (`{field}`, `{{ ... }}`, `TBD`, `TODO`).
- Unredacted session cookies, auth headers, tokens, or third-party personal data.
- Adjectives or urgency inflation in place of demonstrated impact.
- Copy-pasted scanner descriptions unrelated to the target.

## Audit before delivery

1. Read the title and summary alone: is the boundary and impact obvious?
2. Run the reproduction steps against a clean session mentally or in notes.
3. Scan every line for `{`, `{{`, `TBD`, `TODO`, and secret-like keys.
4. Confirm severity matches `zs.core` without relying on tool defaults.
