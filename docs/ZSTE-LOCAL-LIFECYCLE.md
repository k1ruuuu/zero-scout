# ZSTE local lifecycle and review

The internal runtime provisioner is deliberately separate from the tool engine:
it bootstraps the already-declared PyYAML dependency before Zero-Scout can import
it. It is not an adapter for catalog applications. No package-index lookup,
third-party security tooling, arbitrary package installation, or target action is
supported by the provisioner. The existing tool-engine guardrail tests remain
unchanged.

## Internal runtime

Requires Python 3.12+ with venv and ensurepip, a compatible reviewed local PyYAML
6.x wheel, and an independently obtained SHA-256 digest. Run without elevated
privileges. The dedicated workspace must be outside the repository, owned by the
operator, and trusted against concurrent external edits. Do not approve a digest
merely because the downloaded bytes have that hash: verify the release and publisher
using your established software policy first.

From the repository root (replace the example values with your approved local
wheel path and digest):

```bash
python3 scripts/review_runtime.py --workspace "$HOME/.local/share/zero-scout-runtime" provision \
  --wheel /path/to/reviewed/PyYAML-6.x-compatible.whl \
  --approved-sha256 YOUR_REVIEWED_SHA256 --expected-active none
```

The example wheel name is a placeholder, not a real distribution filename.
The provisioner stages a new venv, installs just the pinned wheel with pip's
no-index, no-deps, binary-only and require-hashes flags, verifies the imported
PyYAML release and a basic parse, and runs pip check. No global Python installation
is changed. The active pointer changes only after these checks pass. Failed stages
are removed; earlier environments remain available.

Inspect the active runtime:

```bash
python3 scripts/review_runtime.py --workspace "$HOME/.local/share/zero-scout-runtime" status
```

Use the returned python_path to invoke Zero-Scout from the repository root with
PYTHONPATH=scripts. This does not change the shell's default Python. To update,
repeat provision with a different reviewed wheel/digest and the currently active
runtime_id as --expected-active. To roll back:

```bash
python3 scripts/review_runtime.py --workspace "$HOME/.local/share/zero-scout-runtime" rollback \
  --runtime-id PREVIOUS_RUNTIME_ID --expected-active CURRENT_RUNTIME_ID
```

Rollback rechecks the old environment and switches the pointer; it does not restore
modified binaries or guarantee filesystem integrity. All retained environments
consume disk space. A stale lock after an interrupted process requires operator
inspection; never remove a lock while another operation is running. Python patch
version, OS and architecture must match recorded metadata. This is not a general
dependency resolver; pip check covers the installed dependency metadata and the
exact wheel compatibility check is delegated to pip. A reviewed wheel is still code:
the isolated venv is not a security sandbox. No live catalog compatibility is inferred.

## Offline review workflow

Use a trusted local directory containing already-redacted, owner-supplied files.
The manifest is a JSON-compatible YAML mapping:

```yaml
schema_version: 1
purpose: offline-software-assurance
inputs:
  - id: sample-review
    kind: software-review
    path: tool-review-example.yaml
    sha256: REPLACE_WITH_REVIEWED_FILE_DIGEST
```

Supported kinds: software-review, release-declaration, local-sbom,
resource-manifest and connector-review. Each dispatches a fixed internal reader,
not an external tool. Source paths are relative to the manifest directory.
No URLs, target addresses, shell commands or custom adapters are accepted as
workflow instructions. For resource manifests, their own declared hashes bind
the referenced local files.

Inspect the manifest and file digests first, then obtain the canonical manifest
digest:

```bash
PYTHONPATH=scripts python3 -m zero_scout tools-local-digest review-manifest.yaml
PYTHONPATH=scripts python3 -m zero_scout tools-local-review review-manifest.yaml \
  --approved-digest REVIEWED_MANIFEST_SHA256
```

Approval binds the manifest and file digests, not an authenticated operator identity.
It does not grant any scope authorization. The output combines typed summaries
and source digests; a validation error stops the review. The trusted local
directory requirement still applies: filesystem path checks are not a sandbox
against concurrent hostile changes.

## Individual reviews

```bash
PYTHONPATH=scripts python3 -m zero_scout tools-platform-review resources/local-fixtures/tool-release-example.yaml
PYTHONPATH=scripts python3 -m zero_scout tools-connector-review resources/local-fixtures/connector-review-example.yaml
```

Platform comparison checks whether a declared platform and architecture match
local host metadata. It cannot verify ABI, OS distribution/version support, actual
binary identity, health or publisher. Unknown values remain unknown. The example
release declaration is fictional.

Connector review validates a sanitized declaration (edition, release labels, transport
classification, review flags, evidence reference). It does not read actual host
MCP configuration, establish a connection, authenticate endpoints, or exercise any
Burp function. The fixture is intentionally unverified. A Boolean review flag is a
claim by the operator, not evidence of enforced permission.

## Acceptance and limitations

Unit tests exercise malformed input, digest mismatch, host mismatch/unknown,
duplicate/unsupported fields, local path confinement, explicit consent, workspace
conflicts and non-executing workflow dispatch. CI additionally provisions two real
PyYAML wheels, checks both environments, rejects a stale update and corrupt wheel,
and reactivates the earlier environment. CI fetches the two test wheels in its
dependency setup; the provisioner itself uses only local reviewed bytes.
The CI fixture digest comes from those downloaded bytes for testing, not a
publisher authentication claim. Native OpenCode/Claude/Codex/Gemini/Burp and
catalog-wide platform compatibility remain outside the observed tests.
