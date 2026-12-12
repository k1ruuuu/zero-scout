# Zero-Scout Architecture

Zero-Scout is a capability layer, not a model. It gives an existing AI agent a consistent
method for authorized security research. The agent keeps its own model, tools, and runtime.

## Layers

1. **Universal entry** — `AGENTS.md` and `.agents/AGENTS.md` define discovery and activation.
2. **Registry** — `.agents/manifest.yaml` holds every canonical ID, path, adapter, contract,
   and the 11-phase graph.
3. **Canonical capability** — `skills/zero-scout/SKILL.md`, its rule files, and available
   phase skills are the only source of methodology.
4. **Orchestration** — `workflows/` describes step order, inputs, outputs, and gates.
5. **Knowledge** — `references/` is loaded on demand so the core stays small.
6. **Output** — `templates/` and `zs.schema.finding` define report shape.
7. **Optional execution** — `scripts/`, `integrations/` provide programmatic helpers only.

## Data flow

```
Agent -> universal entry -> manifest -> zs.core -> rules/references -> finding -> report
                                  |
                                  +-> P02 recon -> asset inventory
                                  +-> P03 enumeration -> surface map
                                  +-> P04 research -> candidates ------+
                                  +-> P05 source audit -> source leads -+-> correlation -> P06
                                  +-> P06 validation -> finding -> P09 -> P10
                                  +-> P07 optional access governance -> P08 cleanup -> P09
                                  +-> P09 bug bounty triage -> P10 report generation
```

At no point does an adapter rewrite methodology. See [BOUNDARIES.md](BOUNDARIES.md).

## Language allocation

| Language | Role | Where |
|---|---|---|
| Markdown / YAML | Intelligence (methodology, rules, workflows) | `skills/`, `.agents/`, `workflows/`, `references/`, `templates/`, `docs/` |
| Python | Shared schema validator, phase-specific checks | `scripts/` |
| Bash | Convenience automation | `scripts/checks.sh` |
| TypeScript | Agent integration placeholders | `.opencode/` |
| Go | Future high-performance scanners | reserved |
| TOML / JSON | Host adapter descriptors | `.codex/`, `.opencode/` |

## Phase graph

The manifest and phase graph declare 11 phases. `built` and `available` refer to
repository definitions; they do not establish runtime support. `core-loop.yaml` is a
separate description and does not execute the graph. Workflow declarations include
required/alternative input and output schema IDs. P04 remains a required prerequisite
for P06; P05 is optional and its transition explicitly retains the P04 prerequisite.
P06 and P08 route through P09 before P10. The dispatcher is planning-only; the workflow runner also performs read-only local
evidence review. Textual conditions are not runtime-verified and no external graph recipe is executed. P11 describes host integration. P07 records access governance
and P08 records cleanup evidence. See [COMPATIBILITY.md](COMPATIBILITY.md) and
[ONLINE-REVIEW.md](ONLINE-REVIEW.md).

## Integrity model

Stable IDs (`zs.core`, `zs.phase.*`, `zs.rules.*`, `zs.schema.*`) are referenced
rather than copied. `python3 -m zero_scout validate` checks:

- every registered path exists and IDs are unique,
- canonical frontmatter IDs match the registry,
- the core skill satisfies its contract,
- adapters contain no duplicated canonical text and stay under their line limit,
- registered schema templates cover their declared fields,
- graph and manifest declare the same phases, dependencies are acyclic, and declared
  phase destinations, rule and schema IDs resolve. Authorization rule presence is a
  static check, not proof of enforcement by a host.

## Design decision

Security knowledge changes often; agent hosting mechanisms change separately. Keeping them
in separate layers means a methodology fix is a one-file change and an adapter update never
alters research behavior.
