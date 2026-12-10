# Local review resources

Only benign, invented fixtures are shipped here. The example in local-fixtures is a
software-assurance record, not a payload, wordlist, target list, or configuration
for running security tools. It requires no network access.

For real records retain operator-controlled provenance and revision, applicable license,
review scope and expected digest in the existing offline evidence workflow. A matching
digest establishes content equality with the referenced bytes, not trust or permission.
Do not import live credentials, personal data, raw traffic or unreviewed third-party
resource bundles. Resource acquisition and execution are not implemented.

The fixture is intentionally marked unknown on every decision axis. It exercises
the distinction between record structure and technical verification.

## Local resource integrity check

`PYTHONPATH=scripts python3 -m zero_scout tools-resources-check path/to/manifest.yaml`

The manifest has schema_version 1, reviewed_at (timezone-bearing timestamp), and a resources
list. Each entry specifies id, kind (documentation, license, provenance, synthetic-fixture,
review-record), path relative to the manifest directory, SHA-256, source_ref, license_ref and
revision. Use trusted, operator-supplied local files only. Results contain digests and sizes,
not contents; a digest match is not publisher authentication. No downloads or execution.
