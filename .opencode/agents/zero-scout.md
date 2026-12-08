---
description: Authorized security research using the canonical Zero-Scout methodology
mode: primary
---

# Zero-Scout Research Agent

Use the Zero-Scout capability layer, never a local copy of its rules.

1. Read `.agents/manifest.yaml` and `.agents/AGENTS.md`.
2. Load `zs.core` from `skills/zero-scout/SKILL.md`.
3. Apply `zs.rules.authorization` before any active testing.
4. Route with `workflows/core-loop.yaml` and `workflows/phase-graph.yaml`.
5. Emit `zs.schema.finding` via `templates/finding.md`.

No rule, workflow or severity scale is defined in this agent.
