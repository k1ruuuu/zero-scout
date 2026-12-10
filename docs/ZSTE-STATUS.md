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
| Compatibility | Own runtime self-check; third-party unverified | Exact release and platform records require independent vendor/host review |
| Dependencies | Declaration and local SBOM review | No automatic dependency resolution or installation |
| Health | Own runtime doctor and declaration review | No live health check of third-party tools |
| Output normalization | Software review summaries and flat SBOM inventory subset | No external scanner parser or finding promotion |
| Permission | Local review only | No external action capability or runtime authorization system |
| Audit | Local append and verification | SQLite revision checks, hash chain, optional external head anchor; not immutable |
| Resource integrity | Local digest checks | No download or offensive resource acquisition |
| Update / rollback | Declaration comparison only | No automatic package changes or restoration |
| Dynamic selection | Not implemented | No automatic target-specific tool selection |
| Installer | Not implemented | No unattended provisioning of exploitation tools |
| Burp MCP | Not connected | No live invocation or host configuration changes |
| Tooling knowledge | Author synthesis | Independent Level 4 review and model evaluation outstanding |
| Workflow integration | Documentation only | Existing review CLI and rules remain independent; no active workflow dispatch |

No live tool or native host compatibility claim is made. No component is counted as
complete merely because a schema or a placeholder exists. Existing contract-only
integration entries remain unchanged. Offline tests are not AI reasoning benchmarks.
