---
id: zs.ref.vuln.supply-chain
name: supply-chain-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Supply Chain Playbook

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Dependency confusion | Internal package name in public registry | Integrity: build resolves attacker-controlled package | Check published names from public metadata only | Scope locked to private registry |
| Unpinned CI action | Action reference by mutable tag | Integrity: workflow can change without review | Read pinned workflow in authorized repository | SHA-pinned; a reviewed mutable tag is still a lead |
| Build artifact leakage | Source map, `.env`, `.git`, CI log | Tenant: secret or internal route disclosed | Read only within authorized scope | Artifact contains no live secret |
| Typosquat dependency | Similar package name in manifest | Integrity: wrong package installed | Compare name with official documentation | Package verified and benign |

Never publish a package or claim a namespace to test this class. Supply-chain actions can
affect unrelated systems; any active test needs explicit written authorization.
