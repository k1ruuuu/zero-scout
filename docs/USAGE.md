# Using Zero-Scout

## For an AI agent

1. Read `AGENTS.md` (or `.agents/AGENTS.md`).
2. Read `.agents/manifest.yaml`.
3. Load `zs.core` from `skills/zero-scout/SKILL.md`.
4. Apply `zs.rules.authorization` before active testing.
5. Follow `workflows/core-loop.yaml`.
6. Load `zs.phase.recon` and `workflows/recon.yaml` for P02; apply `zs.rules.scope-triage` and `zs.rules.scope-intelligence` against a current
   versioned scope snapshot before accepting any discovered asset.
7. Load other `references/` only as needed.
8. Load `zs.phase.enumeration` and `workflows/enumeration.yaml` for P03; apply
   `zs.rules.active-safety` before the first active request.
9. Load `zs.phase.vuln-research` and `workflows/vuln-research.yaml` for P04; apply
   `zs.rules.hypothesis-discipline` and load the domain playbook you need.
10. For authorized repositories, load `zs.phase.source-audit` and
    `workflows/source-audit.yaml`; apply `zs.rules.source-evidence` and pin the commit.
11. Load `zs.phase.exploit-validation` and `workflows/validation.yaml` for P06; apply
    `zs.rules.validation` and `zs.rules.poc-discipline` before calling anything a finding.
12. Capture evidence with `zs.rules.evidence`.
13. Optional only: `zs.phase.maintaining-access` (P07) governs continued access; it provides
    no persistence techniques and requires separate written authorization.
14. Optional only: `zs.phase.cleanup-verification` (P08) removes tester-created artifacts
    with owner verification. It is not anti-forensics: never delete logs or alter evidence.
15. Load `zs.phase.bug-bounty` and `workflows/bounty.yaml` for P09; apply
    `zs.rules.submission-gate` before preparing a submission.
16. Load `zs.phase.reporting` and `workflows/reporting.yaml` for P10; apply
    `zs.rules.report-quality` and emit findings using `templates/finding.md`.

No installation is required to use the skill. Markdown and a file reader are enough.

## For a developer

Optional integrity tooling:

```bash
python3 -m pip install -r scripts/requirements.txt   # PyYAML, validator only
python3 -m pip install pytest                        # tests only
PYTHONPATH=scripts python3 -m zero_scout validate
PYTHONPATH=scripts python3 -m pytest -q
./scripts/checks.sh
```

`python3 -m zero_scout list` prints the registry; `info <id>` shows one unit.
`python3 -m zero_scout scopes scope.yaml` validates a current scope snapshot against
`zs.schema.scope`; `python3 -m zero_scout scope-check scope.yaml https://api.example.test
--type url --technique active_read_only` evaluates one destination and technique;
`python3 -m zero_scout evidence evidence.yaml --bundle-root ./evidence` validates evidence
references and verifies artifact SHA-256 values against local bytes; `python3 -m zero_scout
graph graph.yaml` validates attack-surface graph node, edge, and evidence references; `python3 -m zero_scout assets inventory.yaml` validates an asset inventory against
`zs.schema.asset`; `python3 -m zero_scout surfaces surface-map.yaml` validates against
`zs.schema.surface`; `python3 -m zero_scout candidates candidates.yaml` validates against
`zs.schema.candidate`; `python3 -m zero_scout leads leads.yaml` validates against
`zs.schema.source-lead`; `python3 -m zero_scout validations records.yaml` validates against
`zs.schema.validation`; `python3 -m zero_scout sessions sessions.yaml` validates against
`zs.schema.access-session`; `python3 -m zero_scout cleanups cleanups.yaml` validates against
`zs.schema.cleanup-record`; `python3 -m zero_scout submissions submissions.yaml` validates
against `zs.schema.submission`; `python3 -m zero_scout findings finding.yaml` validates against
`zs.schema.finding`; `templates/engagement-state.yaml` is the checkpoint template;
`python3 -m zero_scout state-validate engagement.yaml` checks it;
`python3 -m zero_scout checkpoint engagement.yaml P02 R01 completed --evidence-ref E-001`
saves progress; `python3 -m zero_scout phase-complete engagement.yaml P02` marks a phase
done; `python3 -m zero_scout resume engagement.yaml` prints the safe resume point; `python3 -m zero_scout triage candidate-context.yaml` classifies a candidate;
`python3 -m zero_scout dedup findings.yaml` groups likely duplicates without merging them;
`templates/research-attempt.yaml` defines a logged attempt; `python3 -m zero_scout
research-record engagement.yaml attempt.yaml` persists it; `python3 -m zero_scout
research-plan research-state.yaml` suggests a distinct step using an explicit authorized-technique
allowlist and prior attempts;
`render finding.yaml` renders `templates/finding.md`.
`python3 -m zero_scout adapters` lists and verifies host adapters. None of these
commands contacts a target or submits reports.

## Host adapters

- Universal: `AGENTS.md` / `.agents/AGENTS.md`.
- Claude Code: `.claude/CLAUDE.md` + `.claude/skills/zero-scout/SKILL.md`.
- OpenCode: `.opencode/skills/zero-scout/SKILL.md`.
- Codex: `.agents/skills/zero-scout/SKILL.md` and root `AGENTS.md`.
- Gemini CLI: `.gemini/skills/zero-scout/SKILL.md`.

All four hosts also have supplemental pointers; see `docs/COMPATIBILITY.md`.

See `docs/COMPATIBILITY.md` for adding new host adapters.

Adapters are pointers. Do not add methodology to them.

## Safety note

Zero-Scout requires written authorization for active testing. It is not a license to test
systems you do not own or are not explicitly allowed to test. Stop on scope ambiguity.
