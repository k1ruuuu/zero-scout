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

### Registry and individual records

- `python3 -m zero_scout list` lists registered units; `info <id>` shows one unit.
- `scopes scope.yaml` validates a current scope snapshot; `scope-check scope.yaml TARGET --type url --technique active_read_only` evaluates one target and technique.
- `assets`, `surfaces`, `candidates`, `leads`, `validations`, `sessions`, `cleanups`, `submissions`, and `findings` validate their corresponding YAML records.
- `evidence evidence.yaml --bundle-root ./evidence` validates references and verifies SHA-256 digests against local artifact bytes.
- `graph graph.yaml` validates attack-surface graph nodes, edges, and evidence references.
- `engagement-validate engagement-bundle.yaml` validates cross-record references across assets, surfaces, candidates, source leads, validations, findings, sessions, cleanups, submissions, and evidence.

### Research intelligence

- `triage candidate-context.yaml` classifies a candidate without confirming or reporting it.
- `dedup findings.yaml` groups likely duplicates using a conservative root-cause fingerprint; it never merges findings.
- `research-plan research-state.yaml` suggests a distinct next step using an explicit authorized-technique allowlist and prior attempts.
- `tool-check request.yaml` checks a structured tool request against policy. It does not execute tools; all current tool slots remain contract-only.

### Engagement state

- Start from `templates/engagement-state.yaml`.
- `state-validate engagement.yaml` validates the state file.
- `checkpoint engagement.yaml P02 R01 completed --evidence-ref E-001` saves a checkpoint and preserves evidence references.
- `research-record engagement.yaml attempt.yaml` appends a research attempt.
- `phase-complete engagement.yaml P02` marks a phase complete.
- `resume engagement.yaml` prints the safe resume point without rerunning completed steps.

`render finding.yaml` renders `templates/finding.md`. The CLI does not contact targets,
execute external tools, or submit reports.

## Host adapters

- Universal: `AGENTS.md` / `.agents/AGENTS.md`.
- Claude Code: `.claude/CLAUDE.md` + `.claude/skills/zero-scout/SKILL.md`.
- OpenCode: `.opencode/skills/zero-scout/SKILL.md`.
- Codex: `.agents/skills/zero-scout/SKILL.md` and root `AGENTS.md`.
- Gemini CLI: `.gemini/skills/zero-scout/SKILL.md`.

All four hosts also have supplemental pointers; see `docs/COMPATIBILITY.md`.

See `docs/COMPATIBILITY.md` for host discovery status and `docs/VERSIONING.md` for schema and adapter compatibility rules.

Adapters are pointers. Do not add methodology to them.

## Safety note

Zero-Scout requires written authorization for active testing. It is not a license to test
systems you do not own or are not explicitly allowed to test. Stop on scope ambiguity.

## Optional consolidated review reports

Install `scripts/requirements-extra.txt` alongside the core requirements for CVSS,
PDF/DOCX exports and the local MCP endpoint. Set `PYTHONPATH=scripts` first.

```bash
python -m zero_scout report-export bundle.yaml --format html --output review.html
python -m zero_scout cvss 'CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H'
```

The report input contains a title plus findings, validations and evidence documents.
Each reported finding requires a passed validation and reviewed evidence IDs. Use
`--bundle-root` to verify available artifact bytes. Outputs are review drafts, not
submissions. Raw evidence files are not embedded automatically. Supported formats:
md, json, html, pdf, docx. The CVSS calculator accepts supplied 3.1 and 4.0 vectors.
See docs/LOCAL-MCP.md for local MCP setup.

## Local source review and host diagnostics

With optional dependencies installed, use `python -m zero_scout static-review LOCAL_ROOT file.py --authorization-ref OWNED-CODE-REF` for explicitly selected owned Python source files. The local adapter uses Bandit AST analysis and produces unreviewed issue metadata, never confirmed findings. It does not execute source code or connect to a target. It limits file count, input size and execution time, rejects symlinks and omits raw source excerpts.

Run `python -m zero_scout host-doctor` to inspect CLI availability and native skill file presence. Follow docs/HOST-SMOKE-TEST.md to test actual agent behavior.

### Local evidence archive

`python -m zero_scout report-archive bundle.yaml --bundle-root ./evidence --evidence-id E1 --output review.zip` packages explicitly selected, reviewed artifacts with a manifest and consolidated report. The operator is responsible for confirming redaction before sharing. The report identifies whether CVSS was calculated from a vector or merely supplied as a number.

`python -m zero_scout mcp-local cvss_score arguments.yaml` calls the bundled local stdio server. The client accepts only its three documented capabilities and checks the discovered capability set. No remote server configuration is accepted.
