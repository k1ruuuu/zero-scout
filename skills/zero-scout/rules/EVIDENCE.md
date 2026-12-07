---
id: zs.rules.evidence
name: evidence-discipline
version: 0.1.0
canonical_source: true
applies_to: [zs.core]
---

# Evidence Discipline

Evidence exists to let an independent reviewer repeat the finding without harming anyone.

## Capture order

1. Record the clean preconditions (test accounts, roles, timestamps).
2. Capture the request and response that show the boundary crossing.
3. Capture the impact (another user's data, changed state, error output).
4. Capture the minimal PoC and its result.
5. Annotate fields that were redacted and why.

## Redaction

Always redact:

- Session cookies, auth headers, CSRF tokens, API keys, JWTs.
- Personal data belonging to anyone other than the tester.
- Internal hostnames or IPs if the program explicitly treats them as sensitive.

Never redact:

- The parameter or endpoint that carries the flaw.
- Status codes, timestamps, request identifiers, or the shape of a response body needed
  to understand the impact.

Prefer masking a value over deleting the field. Label the mask, e.g. `Cookie: [REDACTED]`.

## Reproduction

- Steps start from a fresh session and include the exact account roles used.
- Use test accounts controlled by the tester for both sides of a cross-user claim.
- Do not paste real user records into a report.
- If a blind/out-of-band step is needed, show the callback and its timestamp.

## Artifact handling

- Use stable filenames: `<finding-id>-<artifact-type>-<seq>`.
- Store artifacts with the finding ID in the same bundle as the report.
- Do not share artifacts outside the agreed submission channel.
- After submission, rotate any test credential that appeared in evidence.
