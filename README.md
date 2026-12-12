<div align="center">

# Zero-Scout

**Security review skills and tooling for AI agents**

[![Code license: MIT](https://img.shields.io/badge/code-MIT-2563eb)](LICENSE)
[![Content license: CC BY-NC 4.0](https://img.shields.io/badge/content-CC%20BY--NC%204.0-7c3aed)](LICENSE-CONTENT)

[Quick start](#quick-start) · [Repository guide](#repository-guide) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

</div>

Zero-Scout gives an existing AI agent a shared methodology for authorized security reviews. It brings together a canonical skill, a registry of rules and references, structured evidence records, and report templates. The Python CLI supports local tasks such as comparing route coverage, checking finding records, and rendering reports for review.

## Quick start

### Load the skill

Open the repository in your agent and start with the [Zero-Scout core skill](skills/zero-scout/SKILL.md). Use [the registry](manifest.yaml) to resolve referenced IDs and read the [authorization rule](skills/zero-scout/rules/AUTHORIZATION.md) before planning active work. Reading the skill requires only access to the checkout. See the [host compatibility guide](docs/COMPATIBILITY.md) for setup and verification.

### Run a local check

From the repository root, install the Python dependencies in a virtual environment and list the registered units. The commands below use a POSIX shell.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r scripts/requirements.txt
PYTHONPATH=scripts python -m zero_scout list
```

The [usage guide](docs/USAGE.md) shows how to compare route inventories and render a local Markdown report. The [report style reference](references/reporting/REPORT-STYLE.md) describes the HackerOne, Bugcrowd, and YesWeHack layouts.

## From scope to report

| Stage | What the reviewer records |
| --- | --- |
| Scope | The authorization reference, covered assets, exclusions, and applicable limits. |
| Review | The application, code, or configuration examined and the observations that warrant follow-up. |
| Evidence | The affected version, observed behavior, impact, and gaps in the evidence. |
| Reporting | The reviewed finding, redacted supporting evidence, and a concrete remediation. |

Use program-specific disclosure rules when handling a bug bounty report. See the [security policy](SECURITY.md) for handling sensitive records and reporting a vulnerability in Zero-Scout itself.

## Knowledge base

The reference library covers web applications, APIs, networks, mobile apps, IoT, and cloud infrastructure. Start with the [reference index](references/INDEX.md) to find the material for your review. The [playbook standard](references/standards/PLAYBOOK-STANDARD.md) defines how each playbook documents controls, evidence, published cases, and fixes.

## Repository guide

| Area | Where to start |
| --- | --- |
| Agent methodology and rules | [Core skill](skills/zero-scout/SKILL.md) |
| Canonical IDs and data contracts | [Registry](manifest.yaml) |
| Review phases and orchestration | [Architecture](docs/ARCHITECTURE.md) · [Phase graph](workflows/phase-graph.yaml) |
| Knowledge base and technical references | [Reference index](references/INDEX.md) |
| CLI and report workflow | [Usage](docs/USAGE.md) · [Python package](scripts/zero_scout/) · [Templates](templates/) |
| Development and maintenance | [Contributing](CONTRIBUTING.md) |
| Private disclosure and evidence handling | [Security policy](SECURITY.md) |

## Licensing

| Material | License |
| --- | --- |
| Zero-Scout source code, scripts, tests, and machine-readable schemas and runtime configuration | [MIT](LICENSE) |
| Original documentation, Agent Skills, knowledge-base playbooks, and editorial report templates, including prose embedded in structured files | [CC BY-NC 4.0](LICENSE-CONTENT) |
| Third-party material and files carrying a specific license notice | The applicable upstream or file-specific terms apply. Retain the relevant attribution and notices. |

When sharing or adapting Zero-Scout content under CC BY-NC 4.0, credit **Zero-Scout contributors**, link to the source and the license, and indicate changes. The license permits sharing and adaptation for noncommercial purposes under its terms. [Creative Commons deed](https://creativecommons.org/licenses/by-nc/4.0/)

## Acknowledgment

[Claude-BugHunter](https://github.com/elementalsouls/Claude-BugHunter) served as a reference for the documentation layout.
