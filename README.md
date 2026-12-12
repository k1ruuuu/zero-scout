![Zero-Scout banner with illuminated code review panels](assets/zero-scout-banner.webp)

<div align="center">

# Zero-Scout

[![Code license: MIT](https://img.shields.io/badge/code-MIT-2563eb)](LICENSE)
[![Content license: CC BY-NC 4.0](https://img.shields.io/badge/content-CC%20BY--NC%204.0-7c3aed)](LICENSE-CONTENT)

[Install](#install-on-your-agent) · [Usage](docs/USAGE.md#use-the-installed-skill) · [Coverage](#zero-scout-by-the-numbers) · [Star History](#star-history) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

</div>

<!-- project-summary:start -->

> An agent-agnostic toolkit for authorized security reviews · **145 knowledge-base playbooks** · **30 core vulnerability classes** · **118 distinct public records cited** · **11 review phases** · **101 cataloged tools** · local code review, evidence triage, and Markdown report drafting.

<!-- project-summary:end -->

## Zero-Scout by the numbers

<!-- project-metrics:start -->

| Metric | Count | Source |
| --- | ---: | --- |
| Core vulnerability classes | **30** | [Class registry](references/taxonomy/CLASS-REGISTRY.yaml) |
| Registered knowledge-base playbooks | **145** | [Coverage matrix](references/standards/COVERAGE-MATRIX.yaml) · [Reference registry](manifest.yaml) |
| Playbooks with an Advance depth target | **145** | [Playbook standard](references/standards/PLAYBOOK-STANDARD.md) |
| Distinct public records cited in the case index | **118** | [Case provenance](references/standards/CASE-PROVENANCE.json) |
| Review phases | **11** | [Phase graph](workflows/phase-graph.yaml) |
| Tool catalog entries | **101** | [Tool catalog](tools/catalog.json) |

<!-- project-metrics:end -->

The class count excludes aliases, the N-day publication-status label, and the unclassified placeholder. **Advance** describes the target depth under the [playbook standard](references/standards/PLAYBOOK-STANDARD.md). Public record counts include direct cases and related references listed in the case index.

## Install on your agent

| Agent | Project skill directory | Invoke |
| --- | --- | --- |
| Claude Code | `.claude/skills` | `/zero-scout-review` |
| Codex CLI | `.agents/skills` | `$zero-scout-review` |
| OpenCode | `.opencode/skills` | `@zero-scout-review` |
| Hermes Agent | `.hermes/skills` | `/zero-scout-review` |
| Google Antigravity | `.agents/skills` | `/zero-scout-review` |
| Gemini CLI | `.gemini/skills` | Ask for `zero-scout-review` |
| GitHub Copilot CLI | `.github/skills` | `/zero-scout-review` |

[Install the skill](docs/INSTALL.md) in a project or user directory, then [try a read-only review](docs/USAGE.md#use-the-installed-skill) of local source, route records, or existing report evidence.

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
| Installation and examples | [Install](docs/INSTALL.md) · [Use the installed skill](docs/USAGE.md#use-the-installed-skill) |
| Agent methodology and rules | [Core skill](skills/zero-scout/SKILL.md) |
| Canonical IDs and data contracts | [Registry](manifest.yaml) |
| Review phases and orchestration | [Architecture](docs/ARCHITECTURE.md) · [Phase graph](workflows/phase-graph.yaml) |
| Knowledge base and technical references | [Reference index](references/INDEX.md) |
| CLI and report workflow | [Usage](docs/USAGE.md) · [Python package](scripts/zero_scout/) · [Templates](templates/) |
| Development and maintenance | [Contributing](CONTRIBUTING.md) |
| Private disclosure and evidence handling | [Security policy](SECURITY.md) |

## Star History

![Zero-Scout GitHub star history](assets/star-history.svg)

The chart records changes in the total returned by GitHub, starting with the first observation. The [refresh workflow](.github/workflows/star-history.yml) runs when GitHub reports a new star and checks hourly for changes. These triggers run from the repository’s default branch. The source data contains only observation times and totals. [Star history data](assets/star-history.json)

## Licensing

| Material | License |
| --- | --- |
| Zero-Scout source code, scripts, tests, and machine-readable schemas and runtime configuration | [MIT](LICENSE) |
| Original documentation, Agent Skills, knowledge-base playbooks, repository artwork, and editorial report templates, including prose embedded in structured files | [CC BY-NC 4.0](LICENSE-CONTENT) |
| Third-party material and files carrying a specific license notice | The applicable upstream or file-specific terms apply. Retain the relevant attribution and notices. |

When sharing or adapting Zero-Scout content under CC BY-NC 4.0, credit **Zero-Scout contributors**, link to the source and the license, and indicate changes. The license permits sharing and adaptation for noncommercial purposes under its terms. [Creative Commons deed](https://creativecommons.org/licenses/by-nc/4.0/)

---

<div align="center">

**Zero-Scout** · Developed and maintained by [@k1ruuuu](https://github.com/k1ruuuu)

[Project questions and feedback](https://github.com/k1ruuuu/zero-scout/issues) · [Security disclosures](SECURITY.md#report-a-vulnerability-in-zero-scout)

</div>
