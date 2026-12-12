# Contributing to Zero-Scout

[Repository overview](README.md) · [Security policy](SECURITY.md)

Contributions can improve the methodology, correct a source, clarify a report template, or fix the Python tooling. Describe the problem and the expected result in the pull request. Discuss changes that affect several components with the maintainers early.

## Put the change where it belongs

| If you are changing… | Start here |
| --- | --- |
| Review methodology, scope rules, or evidence requirements | [Core skill](skills/zero-scout/SKILL.md) |
| Phase order, inputs, outputs, or gates | [Workflow definitions](workflows/core-loop.yaml) |
| Technical reference or published case study | [Knowledge base and references](references/) |
| Report fields or presentation | [Templates](templates/) |
| Validation, parsing, or CLI behavior | [Python package](scripts/zero_scout/) |
| Host discovery and loading | [Compatibility guide](docs/COMPATIBILITY.md) |

Canonical content is written in English. Give a new canonical unit a unique ID, supply its required metadata, and register its path. Reference the registered ID from companion files so the rule can be maintained in one place. Follow the repository's [canonical unit instructions](docs/CONTRIBUTING.md#adding-a-canonical-unit).

## Write a reviewable playbook

Use the required sections and depth criteria in the [playbook standard](references/standards/PLAYBOOK-STANDARD.md).

- Explain the vulnerability class and affected component, then document prerequisites, observable indicators, evidence limitations, and root cause.
- For case studies, use a real, publicly documented incident. Cite the vendor advisory, published report, or maintainer analysis and identify the affected version when the source provides it.
- Distinguish outcomes documented by the source from your own analysis. Include remediation and explain how a maintainer can verify that the control works.
- Cite external sources and preserve required attribution. Redact credentials, session tokens, personal data, and private engagement identifiers before sharing any evidence.

## Run the repository checks

Use a virtual environment from the repository root and include the check result in the PR.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r scripts/requirements.txt pytest
bash scripts/checks.sh
```

For a documentation change, check the rendered headings, tables, copyable commands, and relative links. For a behavior change, describe the cases you verified and include a regression test when the existing suite misses the failure.

## Open a pull request

1. Put the change on a topic branch and target the branch agreed with the maintainers.
2. Summarize what changed, why it matters, and what you verified. Include source and attribution details for imported or adapted material.
3. Use the private reporting instructions for a security vulnerability or accidental exposure. [Security policy](SECURITY.md)

## Contribution licensing

Submit material you have the right to contribute. Original code and technical configuration follow the [MIT license](LICENSE). Original documentation, skills, playbooks, and editorial templates follow [CC BY-NC 4.0](LICENSE-CONTENT). Identify third-party material and its terms in the PR, and retain its license and notices. [License scope](README.md#licensing)
