---
id: zs.ref.bounty.triage
name: program-triage
version: 0.1.0
canonical_source: true
---

# Program Triage

Read the program terms on the day of submission, not only at intake. Programs edit scope
and exclusions over time.

## What to verify

| Item | Why it matters |
|---|---|
| In-scope assets | Wildcards, exclusions, mobile app IDs, and APIs can differ |
| Out-of-scope classes | Common exclusions (rate limits, headers, self-XSS) waste triage time |
| Environment rules | Production vs staging/QA may have separate rules |
| Safe harbor | Confirms authorized testing boundaries and disclosure terms |
| Rate and account rules | Test account prefixes and request limits prevent account bans |

## Handling edge cases

- If a finding crosses from an in-scope asset into an unlisted third party, stop at the
  in-scope boundary and do not claim the third party's impact.
- If a program distinction between QA and production affects severity, document which
  environment was proven.
- Record the program snapshot or date in `scope_ref`.

## Always-rejected patterns

Do not submit:

- Missing security headers with no demonstrated exploitation path.
- Version banners without a verified, reachable boundary crossing.
- Theoretical risks phrased as "could potentially".
- Self-XSS or local-only issues with no cross-user effect.
- Findings supported only by a scanner label or model explanation.
