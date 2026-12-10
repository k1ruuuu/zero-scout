# Zero-Scout Tool Engine — offline foundation

This change adds a descriptive third-party tool catalog, local environment metadata and
a non-executing inventory command. It does not build or bundle the third-party tools.
The existing ten integration contracts remain reserved and contract-only. There is no
automatic installation, active testing, MCP invocation, scanner orchestration, exploit
selection, or acquisition of offensive resource collections.

## Catalog model

Twenty categories contain five entries each (100 category memberships, 95 unique
tools). The same tool can belong to multiple categories without duplicating identity.
Library, subcommand, compiler feature, GUI, service and collection entries require
manual verification rather than pretending a PATH check can discover them.

Version, license, dependencies, supported OS/architecture and package integrity are
unknown until a human verifies the exact upstream release. Empty compatibility lists
mean unknown, not supported everywhere. A source link is not an installation instruction.
Only representative upstream references are recorded at this stage. No executable
installation commands or target parameters are stored.

## Local interface

From repository root:

```bash
PYTHONPATH=scripts python3 -m zero_scout tools-list
PYTHONPATH=scripts python3 -m zero_scout tools-inventory
```

The first reads catalog metadata; the second reports platform and PATH presence only.
A PATH hit does not authenticate a program (for example, similarly named httpx tools
exist). No executable is launched, no network request is sent, no file is downloaded,
and no package-manager state is modified. An absent entry is not proof of absence
from the machine.

## Burp Suite

Burp Suite is the desired Web/API integration in the design, not a runtime prerequisite
for static review. Its MCP extension must be independently installed and verified by
the operator. The catalog does not create a server, modify a host MCP configuration or
invoke tools. Headless suitability, supported edition and release remain unverified.
See the [BApp listing](https://portswigger.net/bappstore/9952290f04ed4f628e624d0aa9dccebc).

## Governance and remaining design

Installation and assessment permissions are distinct. Future benign dependency management
must account for exact release identity, supply-chain integrity, least privilege,
reviewed changes, disk/resource constraints, and rollback. Resource records should
include provenance, license and revision; the current foundation neither downloads
wordlists nor generates dorks. Do not infer permission from catalog membership,
an installed tool, a local test, or an agent's recommendation.

No Level 4 tooling knowledge or runtime compatibility is claimed. Further independent
review is needed for catalog metadata, tool versions, OS support, local analyzer outputs,
host compatibility and actual model reasoning. Unit tests cover only this read-only
foundation.

## Additional offline review commands

```bash
PYTHONPATH=scripts python3 -m zero_scout tools-environment
PYTHONPATH=scripts python3 -m zero_scout tools-review resources/local-fixtures/tool-review-example.yaml
```

Environment output adds distro identity (Linux), logical CPU count, physical memory
when available, and free space on the repository volume. It does not prove tool
compatibility or effective process resource limits.

The review command checks the structure of operator-supplied release, platform,
license, provenance and review declarations. It reports aggregate counts, timestamp
and a SHA-256 over canonical input JSON; it never dereferences evidence strings or
trusts them as proof. No external tool is invoked. The sample is entirely fictional.

See [tooling assurance](../references/tooling/README.md) for decision boundaries.
The original catalog remains unverified and unchanged. The existing scope and review
commands are separate; none of the tool commands grants authorization or triggers a
workflow. This is not an automated pentest runner or package installer.
