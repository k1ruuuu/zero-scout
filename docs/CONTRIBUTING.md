# Contributing

## Where to change things

- New methodology or tactic -> `skills/zero-scout/` (or `references/` if deep).
- New global rule -> a canonical rule file + an entry in `.agents/manifest.yaml`.
- New orchestration step -> `workflows/core-loop.yaml`.
- New host support -> a thin adapter, not a new copy of the skill.
- New automation -> `scripts/`; keep judgment in Markdown.

## Required checks

```bash
PYTHONPATH=scripts python3 -m zero_scout validate
PYTHONPATH=scripts python3 -m pytest -q
```

Both must pass before merge. The validator rejects duplicate IDs, broken paths, adapter
content drift, and schema/template mismatch.

## Adding a canonical unit

1. Create the file with YAML frontmatter containing `id`, `name`, `version`,
   `description` and `canonical_source: true`.
2. Register the ID and path in `.agents/manifest.yaml`.
3. Reference the new ID from other files; never paste its content.
4. Add a test if the unit introduces a new contract.

## Style

- Canonical content is English.
- Keep `SKILL.md` lean; push depth into `references/`.
- No vague impact language ("could potentially") in finding or report templates.
- Never commit secrets, tokens, or real user data as example evidence.

## Deferred work

See `workflows/phase-graph.yaml`. Implement phases in order and keep contract-only phases
honest: do not describe an unbuilt engine as available.
