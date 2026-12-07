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

## Evidence IDs and integrity

- Assign every artifact a stable evidence ID and reference it from the finding or validation record.
- Record capture time in ISO-8601 with an explicit timezone and normalize comparisons to UTC.
- Compute and retain a SHA-256 digest for each artifact; do not use a filename as an integrity check.
- Link request and response artifacts with `request_ref` and `response_ref` and preserve pinned source commit/path/line metadata for source excerpts.
- Validate related references before report generation. An unresolved evidence reference must block finalization.
- A digest proves byte identity, not that the artifact is truthful, safe, or authorized; human review remains required.

## Artifact handling

- Use stable filenames: `<finding-id>-<artifact-type>-<seq>`.
- Store artifacts with the finding ID in the same bundle as the report.
- Do not share artifacts outside the agreed submission channel.
- After submission, rotate any test credential that appeared in evidence.
