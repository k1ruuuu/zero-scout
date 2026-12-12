# Responsibility Boundaries

The central rule: **write knowledge once, reference it by ID everywhere else.**

## Ownership table

| Directory | Owns | Must not contain |
|---|---|---|
| `skills/` | Methodology, tactics, validation criteria, evidence rules, severity policy | Agent product names, native config formats |
| `manifest.yaml`, `contracts/` | Canonical ID registry and data contracts | Rule bodies, severity scales, workflow prose |
| `workflows/` | Step order, inputs, outputs, gates, IDs | Rewritten methodology |
| `references/` | Deep technical knowledge | Orchestration state |
| `templates/` | Presentation shape | Decision logic |
| `scripts/`, `integrations/` | Optional programmatic execution | Canonical intelligence |

## Practical test

Before adding text anywhere, ask:

1. Does this change what a researcher should do? -> `skills/` or `references/`.
2. Does this change the order or gate of a step? -> `workflows/`.
3. Does this change how a host finds the skill? -> host-managed configuration.
4. Would the same paragraph need editing in two files? -> move it to one canonical file.

## What belongs in code

Code executes; it does not decide. Examples of legitimate code: manifest validation,
artifact naming, deterministic parsing, high-concurrency scanning added in later phases.
A security judgment ("is this in scope?", "is this impact real?") stays in Markdown rules
so it remains reviewable and host-independent.
