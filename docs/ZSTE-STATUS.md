# ZSTE component status

This status distinguishes implemented local software assurance functions from unverified
metadata and offensive automation that is not implemented. It supersedes completion
percentages based on subjective estimates. The catalog currently has 20 categories,
106 category memberships and 101 distinct tools; the count is not a runtime capability.

| Component | Actual status | Evidence or limit |
|---|---|---|
| Registry | Implemented descriptive catalog | Schema checks and minimum category count |
| Environment | Local observations | OS, architecture, Linux distribution, CPU, memory and repository volume; not universal host compatibility |
| Inventory | PATH lookup only | No process launch or identity verification |
| Compatibility | Own runtime self-check; configured host discovery checks | Operator-supplied commands and expected strings only; no model reasoning proof |
| Dependencies | Implemented online dependency closure resolver | Owner-supplied graph; unknown refs and cycles fail closed; no resolver downloads |
| Health | Own runtime doctor and declaration review | No live health check of third-party tools |
| Output normalization | Implemented scanner-to-finding normalization | Owner-supplied mapping; unconfirmed candidates only; no vendor parser or automatic finding promotion |
| Permission | Implemented local default-deny permission ledger | SQLite grants with start and expiry; missing grant database denies CLI MCP and host checks; no external identity or policy system |
| Audit | Local append, verification and owner HMAC attestation | SQLite revision checks, hash chain, optional anchor; shared-key verification does not authenticate an author |
| Resource integrity | Local digest checks | No download or offensive resource acquisition |
| Update / rollback | Implemented operator-supplied action executor with state | Commands come from the owner; `--execute` and a grant are required |
| Dynamic selection | Implemented category-based selection | Catalog and local PATH only; permission-gated, no target-specific inference |
| Installer | Implemented permission-gated action executor | No built-in install recipes; owner supplies exact commands |
| Burp MCP | Native descriptor and client implemented; Burp server operator-supplied | Local config inspection plus JSON-RPC stdio client; no host config changes or Burp install |
| Tooling knowledge | Author synthesis | Independent Level 4 review and model evaluation outstanding |
| Workflow integration | Dry-run planner and recipe review implemented | `dispatch` is inert; `workflow-run --execute` supports local evidence review, not external phase execution |
| Multi-host installer | Implemented | `hosts-install` applies per-host operator recipes through the permission ledger |
| Engagement memory | Implemented | SQLite event append and resume with bounded event types |
| Automated hunting | Online hypothesis engine implemented | `hunt-generate` consumes a surface map; no target calls or exploit selection |
| Advisory refresh | Online normalization implemented | Owner-supplied advisories via local file or approved HTTPS input; no built-in provider feed |
| Disclosed report corpus / harvest | Corpus ingestion and gated harvest implemented | Operator-supplied reports and commands; no automatic source acquisition |
| Independent AI benchmark | Protocol and artifact verification implemented | `benchmark-protocol` checks supplied files; no model run or holdout disclosure proof |

No live tool or native host compatibility claim is made. No component is counted as
complete merely because a schema or a placeholder exists. Existing contract-only
integration entries remain unchanged. Online tests are not AI reasoning benchmarks.

Execution entry points are permission-gated and default to plan-only. Operator-supplied
plans and MCP configurations are not authenticated or sandboxed. Full transaction/concurrency semantics require further review; no publisher identity or model reasoning is
claimed from these checks.

Online MCP declaration review is available for common JSON/TOML/YAML shapes.
It performs no native configuration mutation, connection or runtime verification.

## Runtime safety notes

Online inputs reject redirects and plaintext HTTP except uncredentialed numeric loopback. Environment proxies are not used. Endpoints remain operator-selected; this is not a network sandbox. Only synthetic, validated evaluation cases may be sent to the configured provider; operators must still remove confidential data. Remote harvest recipes cannot execute. Native Burp metadata inspection does not launch a process without a grant. Action execution now requires a separately reviewed recipe digest binding scope, recipe content and resolved executable bytes. Legacy grants do not authorize execution; local recipes and dependencies remain trusted inputs, not sandboxed. State writes use atomic replacement. MCP reads have a bounded deadline. Online hosts must be explicitly approved. Failed commands stop the batch; rollback requires explicit rollback commands. Local evidence review may execute; external phase actions remain unavailable because phase-gate satisfaction cannot be proven. Full host/runtime and independent model verification remain outstanding.

The digest does not authenticate a publisher or bind interpreter dependencies, process environment, or runtime filesystem changes. The local owner must verify these separately. No automatic permission grants or live target tests are added.
