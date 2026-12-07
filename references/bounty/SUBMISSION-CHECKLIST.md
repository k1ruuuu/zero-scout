---
id: zs.ref.bounty.checklist
name: submission-checklist
version: 0.1.0
canonical_source: true
---

# Pre-Submission Checklist

Run this check before moving a submission from `draft` to `ready`.

## Scope and eligibility

- [ ] Target asset matches current program scope.
- [ ] Vulnerability class is not on the exclusion list.
- [ ] Environment (production vs staging) is accurately stated.

## Technical and evidence readiness

- [ ] P06 validation record is `passed`.
- [ ] Minimal PoC reproduced twice from a clean state.
- [ ] Secrets, cookies, tokens, and third-party personal data are redacted.
- [ ] Both attacker and victim test accounts are owned by the tester.

## Severity and clarity

- [ ] Title states class, asset, and concrete impact.
- [ ] Severity argument matches demonstrated impact in `zs.core`.
- [ ] No "could potentially" or speculative claims.
- [ ] `severity_argument_ref` and `duplicate_check_ref` are recorded.
- [ ] Human operator reviewed the package before submission.
