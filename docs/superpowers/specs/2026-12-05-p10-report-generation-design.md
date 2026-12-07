# Zero-Scout P10 — Report Generation — Design Spec

- **Status:** approved (2026-12-05)
- **Depends on:** P06 validation, P09 bug bounty workflows (when submitting to a program)
- **Scope:** report-quality methodology, style and severity-argument references, workflow,
  zero-dependency finding validator and Markdown renderer, tests

## 1. Objective

Turn a validated finding and its redacted evidence bundle into a clear, impact-first,
reproducible report using `zs.schema.finding` and `templates/finding.md` or
`templates/report.md.j2`.

## 2. Decisions

- **Reuse `zs.schema.finding` and existing templates.** No duplicate finding schema.
- **Zero new dependencies.** `findings.py` renders `templates/finding.md` with Python
  stdlib `str.format_map`; `templates/report.md.j2` remains available for Jinja2 users.
- **Enforce quality rules in code where deterministic:** reject `"could potentially"` in
  `summary`/`impact`, reject leftover template placeholders, and require `confirmed`
  confidence for `confirmed`/`submitted` status.

## 3. Deliverables

| ID | File | Purpose |
|---|---|---|
| `zs.phase.reporting` | `skills/zero-scout/phases/P10-report-generation.md` | Canonical reporting methodology |
| `zs.rules.report-quality` | `skills/zero-scout/rules/REPORT-QUALITY.md` | Factual tone, redaction, placeholder audit |
| `zs.ref.reporting.style` | `references/reporting/REPORT-STYLE.md` | Impact-first structure and title formula |
| `zs.ref.reporting.severity` | `references/reporting/SEVERITY-ARGUMENTS.md` | Evidence-backed severity and downgrade counters |
| `zs.workflow.reporting` | `workflows/reporting.yaml` | G01-G05 orchestration |
| `zs.tool.report.contract` | `integrations/contracts/report-tool.yaml` | Future tool adapter contract |
| — | `scripts/zero_scout/findings.py` | Finding validator and Markdown renderer |
| — | `tests/test_reporting.py` | Coverage |

## 4. Data flow

```
P06 finding + evidence (P09 ready if bounty) -> template draft -> impact & severity review
    -> redaction & placeholder audit -> final report bundle
```

## 5. CLI behavior

- `python3 -m zero_scout findings <file>` validates a single finding or a `findings:` list
  against `zs.schema.finding` plus `zs.rules.report-quality` checks.
- `python3 -m zero_scout render <file>` validates a single finding and writes rendered
  Markdown from `templates/finding.md` to stdout.

## 6. Verification

- Existing 157 tests remain green.
- New tests cover finding validation, speculative-language rejection, placeholder
  rejection, Markdown rendering, workflow references, phase status, and CLI commands.

## 7. Non-goals

- No PDF/DOCX binary generation.
- No platform API upload.
