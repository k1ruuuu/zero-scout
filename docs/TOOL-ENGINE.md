# Zero-Scout Tool Engine — online foundation

This change adds a descriptive third-party tool catalog, local environment metadata and
a non-executing inventory command. It does not build or bundle the third-party tools.
The existing ten integration contracts remain reserved and contract-only. There is no
automatic installation, active testing, MCP invocation, scanner orchestration, exploit
selection, or acquisition of offensive resource collections.

## Catalog model

Twenty categories contain at least five entries each (106 category memberships, 101 unique
tools at this revision). Five is a floor, not a ceiling. The same tool can belong to multiple categories without duplicating identity.
Library, subcommand, compiler feature, GUI, service and collection entries require
manual verification rather than pretending a PATH check can discover them.

Version, license, dependencies, supported OS/architecture and package integrity are
unknown until a human verifies the exact upstream release. Empty compatibility lists
mean unknown, not supported everywhere. A source link is not an installation instruction.
Only representative upstream references are recorded at this stage. No executable
installation commands or target parameters are stored.

## Local interface

From repository root:

```bash
PYTHONPATH=scripts python3 -m zero_scout tools-list
PYTHONPATH=scripts python3 -m zero_scout tools-inventory
```

The first reads catalog metadata; the second reports platform and PATH presence only.
A PATH hit does not authenticate a program (for example, similarly named httpx tools
exist). No executable is launched, no network request is sent, no file is downloaded,
and no package-manager state is modified. An absent entry is not proof of absence
from the machine.

## Burp Suite

Burp Suite is the desired Web/API integration in the design, not a runtime prerequisite
for static review. Its MCP extension must be independently installed and verified by
the operator. The catalog does not create a server, modify a host MCP configuration or
invoke tools. Headless suitability, supported edition and release remain unverified.
See the [BApp listing](https://portswigger.net/bappstore/9952290f04ed4f628e624d0aa9dccebc).

## Governance and remaining design

Installation and assessment permissions are distinct. Future benign dependency management
must account for exact release identity, supply-chain integrity, least privilege,
reviewed changes, disk/resource constraints, and rollback. Resource records should
include provenance, license and revision; the current foundation neither downloads
wordlists nor generates dorks. Do not infer permission from catalog membership,
an installed tool, a local test, or an agent's recommendation.

No Level 4 tooling knowledge or runtime compatibility is claimed. Further independent
review is needed for catalog metadata, tool versions, OS support, local analyzer outputs,
host compatibility and actual model reasoning. Unit tests cover only this read-only
foundation.

## Additional online review commands

```bash
PYTHONPATH=scripts python3 -m zero_scout tools-environment
PYTHONPATH=scripts python3 -m zero_scout tools-review resources/local-fixtures/tool-review-example.yaml
```

Environment output adds distro identity (Linux), logical CPU count, physical memory
when available, and free space on the repository volume. It does not prove tool
compatibility or effective process resource limits.

The review command checks the structure of operator-supplied release, platform,
license, provenance and review declarations. It reports aggregate counts, timestamp
and a SHA-256 over canonical input JSON; it never dereferences evidence strings or
trusts them as proof. No external tool is invoked. The sample is entirely fictional.

See [tooling assurance](../references/tooling/README.md) for decision boundaries.
The original catalog remains unverified and unchanged. The existing scope and review
commands are separate; none of the tool commands grants authorization or triggers a
workflow. This is not an automated pentest runner or package installer.

## Local resource integrity and coverage limits

`tools-resources-check <manifest.yaml>` checks local documentation, license, provenance,
synthetic fixtures and review records against supplied SHA-256 values. Use an explicitly
trusted local directory; the path checks are not a sandbox against concurrent filesystem
changes. Missing files, duplicate paths, invalid metadata and digest mismatches fail closed.
This does not authenticate publishers or download artifacts.

The catalog count is a breadth metric, not a claim of validated capabilities. Added static
quality, SBOM and report-review entries are unverified until release-specific review.
Reconnaissance, scanning/enumeration, vulnerability assessment and exploitation are not
universal tool requirements: e.g. reporting is a documentation concern. The catalog is
not an executable mapping to attack stages and does not provide exploit selection,
installation or orchestration. For defensive review, use independently provided inventories,
configuration records, source review evidence and owner-maintained local regression reports.

Remaining limits: no verified cross-platform release matrix, dependency resolver, automatic
third-party installation, live MCP integration, scanner-output parser, permission enforcement,
automatic rollback, native host end-to-end tests or independently
verified Level 4 knowledge. No such capability is inferred from the passing unit tests.

## Review audit ledger

The local review audit ledger records validated aggregate software review summaries, not
raw review text, installed tools or executed commands. It appends revisions transactionally
with optimistic revision checks and a SHA-256 chain. Use a trusted local directory; a
fresh SQLite database is created with restrictive permissions where supported.

```bash
PYTHONPATH=scripts python3 -m zero_scout tools-audit-save review-audit.sqlite3 resources/local-fixtures/tool-review-example.yaml --expected-revision 0
PYTHONPATH=scripts python3 -m zero_scout tools-audit-verify review-audit.sqlite3
```

Keep the returned head digest independently; pass it as `--expected-head` to detect
replacement or truncation. Without an external anchor, a consistent local chain does not
prove the history was not rewritten. This is not an authenticated or immutable audit log,
and verifies neither publisher identity nor operator authority. The ledger does not
dispatch tools, control installations or modify target state.

See [component status](ZSTE-STATUS.md) for the exact implementation boundaries.

## Runtime doctor and defensive inventory review

```bash
PYTHONPATH=scripts python3 -m zero_scout tools-doctor
PYTHONPATH=scripts python3 -m zero_scout tools-sbom-review resources/local-fixtures/sbom-example.json
PYTHONPATH=scripts python3 -m zero_scout tools-review-diff resources/local-fixtures/tool-review-example.yaml resources/local-fixtures/tool-review-example.yaml
```

Doctor checks the running Python minimum (3.12), PyYAML minimum (6.0, ordinary
final releases only), strict-loader duplicate/alias rejection, an in-memory SQLite
rollback and repository integrity. A failed check returns a nonzero exit code.
This checks Zero-Scout itself, not the health or compatibility of 101 catalog entries.
If a core dependency cannot be imported, the existing CLI cannot start.

The BOM command imports a bounded local flat CycloneDX 1.6/1.7 JSON subset and
summarizes component and dependency references. It rejects unsupported nested
components, services and dependency provides fields instead of silently assuming
their semantics. It reports missing versions, missing references and unresolved
edges separately. Missing graph records are not evidence of no dependencies.
Only aggregate counts and the input digest are emitted. The implementation is
not a full schema validator, vulnerability scanner or package resolver. Other
unconsumed fields do not become trusted evidence; no URLs are fetched.
`tools-verify <declaration.yaml>` checks owner-supplied release records against the
descriptive catalog: known tool ID, exact release string, platform, architecture,
lowercase SHA-256, timezone-aware review time, source/license references and reviewer.
It reports only declaration consistency. It does not authenticate a publisher, fetch a
source, execute a tool, change the catalog, or grant authorization. See
`resources/local-fixtures/tool-release-example.yaml` for the synthetic shape.

Reference: https://cyclonedx.org/docs/1.7/json/ and
https://cyclonedx.org/use-cases/software-dependencies/.

The declaration diff reports added/removed tool records and changed field names
without executing or modifying software. It is a review aid for owner-managed
release changes, not a package update or rollback manager.

Release declarations can be checked with `tools-verify <declaration.yaml>`. The command
validates catalog membership, release, platform, architecture, a lowercase SHA-256,
timezone-aware review time and source/license references supplied by the owner. It does
not authenticate a publisher, fetch a source, mutate the catalog or grant authorization.

The audit ledger can be owner-attested online with `tools-audit-attest <db> --hmac-key-file
<key>` and checked with `tools-audit-verify <db> --attestation <file> --hmac-key-file <key>`.
The stdlib HMAC proves that the head was signed by whoever held the supplied key; it does
not make the ledger immutable, identify the owner, or detect a writer who also holds the key.
Never commit or print the key.

## Review assurance hardening

Imported scanner records must remain unconfirmed candidates; normalization rejects
unsupported mapping fields and ambiguous JSON. Release records reject extra fields
and do not return verified IDs for partially rejected bundles. Permission decisions
respect the declared start time and expiry. Missing permission databases deny host
checks and CLI MCP discovery/calls; a local grant is not independent authorization.
Attestation outputs must be new files. The HMAC result reports shared_key_verified,
not author identity. Existing operator-configured execution and MCP facilities remain
unverified against real hosts; the current status table supersedes the historical
foundation description above. No additional execution recipes or integrations are added.

## Online MCP declaration review

`mcp-config-review <local-config>` reports whether a Burp declaration exists and
whether command or URL metadata is declared, using common JSON, TOML and
operator YAML container shapes. Output does not expose commands, arguments,
URLs, headers or credentials. It rejects ambiguous containers; a declaration
with both command and URL is reported as ambiguous. The command never writes
host configuration, selects a transport, starts a process or opens a connection.
This is a shape review, not full host schema validation or a live Burp check.

Design comparison: Claude-BugHunter's multi-harness documentation describes
native MCP configuration integration, whereas this independent review helper
only examines existing metadata. Reference revision:
https://github.com/elementalsouls/Claude-BugHunter/blob/552974dfb47a9bc7f2911be581e79cb48ef43130/docs/multi-harness.md
No external source code or skill content is copied.

## Local runtime hardening

For action execution (including harvest), a local owner grant must contain `recipe_digest` matching the reviewed action row and authorization reference. `zero_scout.tool_actions.recipe_digest(row, scope)` computes the digest over recipe content and resolved executable bytes; it never executes the recipe. Review the exact recipe independently before recording the grant. Legacy grants remain readable but cannot authorize action execution. State files use atomic replacement; concurrent writers still require external coordination. External HTTPS destinations require explicit host approval through `ZS_APPROVED_ONLINE_HOSTS` (comma-separated exact hostnames). Numeric loopback remains available for uncredentialed synthetic fixtures. Redirects are rejected. This is not a sandbox, publisher attestation, or DNS isolation control.

The workflow runner supports actual read-only local evidence review with `--execute`. Supply a local actions document containing exactly `schema_version: 1`, `authorization_ref` matching the request, and `local_review` containing the inline review bundle described in [ONLINE-REVIEW.md](ONLINE-REVIEW.md). Evidence paths resolve relative to the actions file. Invalid scope metadata, document references or evidence hashes fail the command; success reports review counts, not external phase completion. No external graph recipe is executed because textual phase conditions cannot certify authorization, validation or cleanup. Separate operator-reviewed local maintenance actions remain subject to the recipe-bound permission ledger.
