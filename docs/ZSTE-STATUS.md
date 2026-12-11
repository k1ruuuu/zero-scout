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
| Dependencies | Implemented offline dependency closure resolver | Owner-supplied graph; unknown refs and cycles fail closed; no resolver downloads |
| Health | Own runtime doctor and declaration review | No live health check of third-party tools |
| Output normalization | Implemented scanner-to-finding normalization | Owner-supplied mapping; unconfirmed candidates only; no vendor parser or automatic finding promotion |
| Permission | Implemented local default-deny permission ledger | SQLite grants with start and expiry; missing grant database denies CLI MCP and host checks; no external identity or policy system |
| Audit | Local append, verification and owner HMAC attestation | SQLite revision checks, hash chain, optional anchor; shared-key verification does not authenticate an author |
| Resource integrity | Local digest checks | No download or offensive resource acquisition |
| Update / rollback | Implemented operator-supplied action executor with state | Commands come from the owner; `--execute` and a grant are required |
| Dynamic selection | Implemented category-based selection | Catalog and local PATH only; permission-gated, no target-specific inference |
| Installer | Implemented permission-gated action executor | No built-in install recipes; owner supplies exact commands |
| Burp MCP | MCP client implemented; server operator-supplied | JSON-RPC over configured stdio server; no host config changes or Burp install |
| Tooling knowledge | Author synthesis | Independent Level 4 review and model evaluation outstanding |
| Workflow integration | Dry-run dispatcher implemented | `zero_scout dispatch` resolves registered transitions and emits no execution |

No live tool or native host compatibility claim is made. No component is counted as
complete merely because a schema or a placeholder exists. Existing contract-only
integration entries remain unchanged. Offline tests are not AI reasoning benchmarks.

Review assurance changes restrict existing execution entry points; they add no tool
execution capability. Operator-supplied execution plans and MCP configurations are
not authenticated or sandboxed. Dependency ordering and rollback semantics require
further review; no new execution integration is claimed.

Offline MCP declaration review is available for common JSON/TOML/YAML shapes.
It performs no native configuration mutation, connection or runtime verification.
