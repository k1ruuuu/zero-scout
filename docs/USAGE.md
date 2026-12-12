# Using Zero-Scout

## Use the installed skill

Open a session in the workspace you want to review. Invoke `zero-scout-review` with your host's shortcut or name it in the prompt as shown in the [installation guide](INSTALL.md#choose-the-installation-path). If the skill is missing, check the workspace root, destination path, and host trust settings, then start a new session.

### First run

Paste this after selecting the skill:

```text
Use zero-scout-review. Read only package.json and the local configuration files I
provide. Identify settings that need a maintainer's review, cite each file and
line, and propose a fix or follow-up for each observation. Keep the review offline
and leave the files unchanged.
```

Replace `package.json` with a file that exists in your project. The response should include the files reviewed, evidence for each observation, any missing context, and a remediation or follow-up.

### Review notes and route inventories

| Task | What to send |
| --- | --- |
| Review a code change | "Use zero-scout-review to read the local diff for the files I list. Check whether it changes an access policy, cite what you found, and propose a regression assertion." |
| Compare route coverage | "Compare the registered and reviewed entries in my local `routes.yaml` for the same deployment. List missing entries by service, HTTP method, route template, and role." |
| Improve a report | "Review my already-redacted notes for unsupported claims. Preserve the evidence IDs and draft a remediation section for maintainer review." |

The [local route coverage example](#compare-registered-routes-with-review-records) includes a runnable input for the optional Python CLI. See the [report layout reference](../references/reporting/REPORT-STYLE.md) for report fields.

## Core methodology reference

1. Load `zs.core` from `skills/zero-scout/SKILL.md`.
2. Use `manifest.yaml` to resolve referenced IDs from the repository root.
4. Apply `zs.rules.authorization` before active testing.
5. Follow `workflows/core-loop.yaml`.
6. Load `zs.phase.recon` and `workflows/recon.yaml` for P02; apply `zs.rules.scope-triage`
   before accepting any discovered asset.
7. Load other `references/` only as needed.
8. Load `zs.phase.enumeration` and `workflows/enumeration.yaml` for P03; apply
   `zs.rules.active-safety` before the first active request.
9. From P03, run P04 (`zs.phase.vuln-research`) and optional P05
   (`zs.phase.source-audit`) in parallel. Neither consumes the other's output.
10. Load `workflows/correlation.yaml` and apply `zs.rules.candidate-correlation` to merge
    behavioral candidates with source leads before P06.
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
    `zs.rules.report-quality` and use the requested report style. Default to HackerOne.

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
`python3 -m zero_scout assets inventory.yaml` validates an asset inventory against
`zs.schema.asset`; `python3 -m zero_scout surfaces surface-map.yaml` validates against
`zs.schema.surface`; `python3 -m zero_scout candidates candidates.yaml` validates against
`zs.schema.candidate`; `python3 -m zero_scout leads leads.yaml` validates against
`zs.schema.source-lead`; `python3 -m zero_scout validations records.yaml` validates against
`zs.schema.validation`; `python3 -m zero_scout sessions sessions.yaml` validates against
`zs.schema.access-session`; `python3 -m zero_scout cleanups cleanups.yaml` validates against
`zs.schema.cleanup-record`; `python3 -m zero_scout submissions submissions.yaml` validates
against `zs.schema.submission`; `python3 -m zero_scout findings finding.yaml` validates against
`zs.schema.finding` and `render finding.yaml` produces a HackerOne-style Markdown draft.
`python3 -m zero_scout versions` checks component version compatibility,
`python3 -m zero_scout dedup records.yaml` fingerprints duplicate candidates,
and `python3 -m zero_scout graph bundle.yaml` builds an attack surface graph.
None of these commands contacts a target or submits reports.

## Compare registered routes with review records

Use records from the same release and environment. Include application routers,
API specifications, gateway mounts and feature-gated routes in the owner-provided
inventory. Record separate entries for distinct methods, services and review contexts,
such as application roles.

```yaml
schema_version: 1
deployment_ref: app-staging-release-42
registered:
  - {service: app.example.test, method: GET, path: "/api/items/{id}", context: member}
  - {service: app.example.test, method: PATCH, path: "/api/items/{id}", context: owner}
reviewed:
  - {service: app.example.test, method: GET, path: "/api/items/{id}", context: member}
```

Use the registered route template on both sides. Matching is exact, including
path case and trailing slashes. Omitted `context` is `default`. Each list can
combine entries from multiple local sources. Duplicate entries count once.

```bash
PYTHONPATH=scripts python3 -m zero_scout route-coverage routes.yaml
```

Add declared operations from local OpenAPI 3.0 or 3.1 documents with
`--openapi SERVICE FILE`. Repeat the option for multiple documents. Imported
operations have the default context and use paths relative to the API mount.
Use `--openapi-mount SERVICE PREFIX FILE` to prefix operations with the mount
declared by the application owner. This does not infer a prefix from OpenAPI
`servers`. Bundle path item references before import. Use the same service and
path convention in the review records. Include role-specific routes, gateway-only
registrations and feature-gated endpoints explicitly in the inventory.

```bash
PYTHONPATH=scripts python3 -m zero_scout route-coverage routes.yaml \
  --inventory gateway-routes.yaml \
  --openapi-mount app.example.test /api/v2 openapi.yaml
```

Repeat `--inventory FILE` for other router exports or review records. Each file
uses the same envelope as `routes.yaml` and must declare the same `deployment_ref`.
For OpenAPI files, use the spec for that deployment; the format has no
Zero-Scout deployment identifier to cross-check.

The JSON result shows registered routes without a review (`missing`) and review
records absent from the registered inventory (`reviewed_only`). The command exits
with status 1 for mismatches and 0 when the sets agree. Completeness applies to
the supplied inventory for the specified deployment. It cannot establish coverage
for routes omitted from all sources.

### Choose evidence sources for defensive review

Choose tools by the artifact and control you need to review. Multiple playbooks can
use the same tool or evidence:

| Review area | Tool or evidence | What to record |
|---|---|---|
| Route inventory | Framework route exports, gateway configuration and OpenAPI checked with `route-coverage` | Release, service, method, route template and review context |
| Application controls | Static analysis of owned source with Semgrep or CodeQL | Tool version, source commit and reviewer-checked result |
| Dependencies | CI-generated CycloneDX files with `tools-sbom-review` | Component identity and version; any dependency graph gaps |
| Fix verification | Application-owned regression test results from CI | Control expectation, inputs' fixture IDs and expected/actual results |

## Choose a report layout

In a prompt, request a layout (for example, “Use the YesWeHack report style”).
To have the agent offer the choices, ask it to ask which report style to use.
In the CLI, select a style explicitly or ask for it interactively:

```bash
PYTHONPATH=scripts python3 -m zero_scout render finding.yaml
PYTHONPATH=scripts python3 -m zero_scout render finding.yaml --style bugcrowd
PYTHONPATH=scripts python3 -m zero_scout render finding.yaml --style yeswehack
PYTHONPATH=scripts python3 -m zero_scout render finding.yaml --ask-style
```

The CLI renders a local draft from the supplied finding. Press Enter at the
prompt to choose HackerOne. Follow any extra field requirements in the program brief.

## Host discovery

See [host compatibility](COMPATIBILITY.md) for skill discovery and repository smoke tests.

## Safety note

Zero-Scout requires written authorization for active testing. It is not a license to test
systems you do not own or are not explicitly allowed to test. Stop on scope ambiguity.
