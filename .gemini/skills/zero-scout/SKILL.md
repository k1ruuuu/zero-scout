---
name: zero-scout
description: >
  Universal security research capability layer for authorized vulnerability discovery,
  validation, and reporting. Entry point for the canonical Zero-Scout methodology at
  skills/zero-scout/SKILL.md. Use for authorized security research only.
---

# Zero-Scout

Pointer only. Load `.agents/manifest.yaml`, then the canonical skill `zs.core` at
`skills/zero-scout/SKILL.md`. Apply `zs.rules.authorization` before any active testing.
Route with `workflows/core-loop.yaml` and `workflows/phase-graph.yaml`.
Emit `zs.schema.finding` via `templates/finding.md`.

This file intentionally contains no methodology.
