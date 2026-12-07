# Versioning and Compatibility Contract

## Version layers

Zero-Scout has three independent version layers:

1. **Framework release** — `version` in `.agents/manifest.yaml` follows Semantic Versioning.
2. **Manifest format** — `schema_version` identifies the manifest structure. A format-breaking change increments this value.
3. **Data schemas** — each contract schema has its own `version`. Schema versions change independently from the framework release.

## Compatibility rules

- Canonical IDs are stable public references. Do not rename or reuse an ID for a different concept.
- Adding an optional field, optional workflow input, or additive adapter is a minor-compatible change.
- Removing or renaming a required field, changing enum meaning, changing a hard phase dependency, or changing a security gate is a breaking change.
- A breaking data-schema change increments that schema's major version and the framework major version when existing workflows or agents can no longer consume the old format.
- A manifest format change increments `schema_version`; update the validator and fixture tests in the same change.
- Adapter entry points remain thin pointers to `zs.core`. They do not own independent copies of the security methodology.
- Host runtime compatibility is version-specific. Record the tested host version and smoke-test date in `docs/COMPATIBILITY.md`; never infer it from the presence of a skill file.

## Change procedure

1. Update the affected schema or workflow contract.
2. Update `.agents/manifest.yaml` and all dependent templates.
3. Add migration notes for breaking changes.
4. Add positive and negative fixtures.
5. Run `./scripts/checks.sh`.
6. Update compatibility status only after host-specific runtime tests pass.

## Current baseline

- Framework release: `0.2.0`.
- Manifest format: `1`.
- Native skill paths: configured for Codex, Claude Code, OpenCode, and Gemini CLI.
- Runtime host compatibility: not yet smoke-tested.
