---
name: zero-scout
description: >
  Universal security research capability layer for authorized vulnerability
  discovery, validation, and reporting. Loads the canonical methodology from
  skills/zero-scout/SKILL.md.
---

# Zero-Scout

Pointer only. Load `.agents/manifest.yaml` and the canonical skill with ID `zs.core`
at `skills/zero-scout/SKILL.md`. Follow `zs.rules.authorization`, `zs.rules.validation`,
and `zs.rules.evidence`. Route with `workflows/core-loop.yaml` and
`workflows/phase-graph.yaml`. Emit `zs.schema.finding` via `templates/finding.md`.

This file intentionally contains no methodology.
