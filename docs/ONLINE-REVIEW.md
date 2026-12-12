# Online review and checkpointing

The CLI accepts records and redacted evidence already supplied by the operator. It does not resolve domains, follow redirects, run tests against a target, or submit reports. A review decision or a saved checkpoint grants no authority for external actions.

```sh
export PYTHONPATH=scripts
python3 -m zero_scout scope-check scope.yaml
python3 -m zero_scout review-bundle bundle.yaml
python3 -m zero_scout state-save engagement.sqlite3 checkpoint.yaml --expected-revision 0
python3 -m zero_scout state-resume engagement.sqlite3
python3 -m zero_scout state-resume engagement.sqlite3 --checkpoint-input > next-checkpoint.json
python3 -m zero_scout state-resume engagement.sqlite3 --revision 1 --evidence-id E01 > restored.txt
```

`scope-check` parses an owner-supplied policy. `review-bundle` outputs normalized JSON. `state-save` returns only the engagement ID, revision and save time. `state-resume` returns the saved review, or writes one evidence file's bytes to stdout when an evidence ID is specified. Invalid input exits with status 1. A properly formed scope file with expired or excluded assets still exits with status 0; consumers must inspect each asset's status.

## Scope policy v1

```yaml
schema_version: 1
authorization_ref: scope-record-001
expires_at: '2030-01-01T00:00:00Z'
include: ['*.example.test']
exclude: ['staging.example.test']
assets:
  - host: app.example.test
    authorization_ref: scope-record-001
    ownership: confirmed
    ownership_ref: owner-record-001
observed_links: []
```

Each entry is checked independently. Includes are exact or wildcard DNS names; `*.example.test` matches descendants, not the apex. An exact exclusion also excludes its descendants. Expiry is inclusive and an asset's optional `expires_at` can shorten the policy window. `observed_links` takes `{kind, source, destination, evidence_ref}` entries for previously observed `redirect` or `cname` links. A missing, ineligible or cyclic destination makes the upstream relationship unverified. `recorded-in-scope` only means the supplied metadata passed these checks. The CLI does not authenticate the authorization document, prove ownership, accept IP/CIDR/path scope, or discover unrecorded links.

## Review bundle v1

A bundle has `schema_version: 1` and collections `documents`, `evidence`, and `reviews`. `documents` maps the existing CLI collection names (`assets`, `surfaces`, `candidates`, `leads`, `validations`, `sessions`, `cleanups`, `submissions`, `findings`) to inline documents in their original schema shapes. Include both sides of every checked relationship; references between records are bare IDs. The checker verifies authorization reference consistency between documents that declare `authorization_ref`. Legacy provenance fields that describe external files or tickets are still metadata.

Each evidence row has an `id`, `kind`, timezone-aware `timestamp`, bundle-relative `path` and lowercase SHA-256 `sha256`. Allowed kinds: `request`, `response`, `source`, `control`, `validation`. `response` requires a `request_ref` to earlier or simultaneous request evidence, `source` requires a full `commit` ID, and `validation` requires `validation_ref` to the matching record. Timestamps on evidence normalize to UTC. SHA-256 proves that bytes match the recorded digest; the CLI cannot prove that artifacts are authentic or that their contents were redacted. Only import already redacted artifacts. Files are capped at 4 MiB each and 32 MiB across unique digests per revision.

Each review has `id`, `candidate_ref`, `disposition`, `reason`, and `evidence_ids`. Allowed dispositions are `actual-vulnerability`, `expected-behavior`, `configuration-issue`, `scanner-false-positive`, `insufficient-evidence`, and `duplicate-root-cause`. A confidence label alone cannot confirm a finding or dismiss a scanner result. The first, second and fourth dispositions require a control artifact. A confirmed or submitted finding additionally needs a review with `finding_ref`, `validation_ref`, a matching passed validation record and its artifact, and a linked observation. A duplicate disposition uses `duplicate_of` to record a human judgment. Confirmed findings carry a root fingerprint from `component`, `endpoint`, `root_cause` and finding class, and a separate fingerprint for the set of artifact digests. Exact root matches are listed as `possible_duplicates` for human review. Nothing is auto-merged or submitted.

## Checkpoint v1

The input has `state_version: 1`, `engagement_id`, `progress: {status, pending}` and `bundle` (the bundle inline). Status is `inventory`, `in-review`, or `ready-for-human-review`; `pending` is a list of notes for a human reviewer. `ready-for-human-review` is a progress label, not a validation or submission decision.

Use expected revision `0` to create a database. To continue, read the current revision number and export its input with `--checkpoint-input`. Edit the exported JSON, then pass it to `state-save` with `--expected-revision` set to the revision number you read. Keep inputs in the same directory when adding new evidence by relative path. The database keeps each revision and copies artifacts by digest. Existing evidence can carry forward without its original file if its ID, path and digest match the previous revision. Conflicting revisions fail instead of overwriting progress. Keep the local database and any extracted files private and outside version control. The database is not encrypted or signed; its hash checks detect inconsistencies and do not defend against someone who can rewrite both data and hashes.

## Format compatibility

The existing registry checks `schema_version: 1`. Existing collection contracts retain their own `version: 0.1.0` and existing standalone commands. The new scope and bundle envelopes require `schema_version: 1`; the checkpoint envelope and SQLite format require version `1`. The CLI rejects unsupported versions of those formats. A version match does not imply host adapter discovery or execution compatibility.

## Transport policy

External inputs and evaluation endpoints require explicit exact-host approval in `ZS_APPROVED_ONLINE_HOSTS`. HTTPS is required except for uncredentialed numeric loopback fixtures. Redirects and environment proxies are disabled. Only reviewed synthetic evaluation records may be sent to a provider. This does not establish DNS isolation or provider confidentiality. The owner must use an isolated environment and avoid real evidence or secrets.
