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
| Compatibility | Local comparison of owner-declared OS/architecture and own runtime health | Catalog releases, ABI, and live third-party compatibility remain unverified |
| Dependencies | Internal PyYAML exact-wheel provisioning and installed dependency check; declaration/SBOM review | No general third-party dependency resolver |
| Health | Own runtime doctor, managed runtime import test and pip check; declaration review | No live health check of catalog tools |
| Output normalization | Unified local review summaries, flat SBOM inventory subset and declared platform/connector metadata | No external scanner parser or finding promotion |
| Permission | Manifest digest approval and explicit expected-active revision for local operations | Operator intent, not authenticated identity or target authorization |
| Audit | Local append, verification and shared-key attestation | SQLite revision checks, hash chain, optional external head anchor/HMAC; not immutable or proof of personal identity |
| Resource integrity | Local digest checks | No download or offensive resource acquisition |
| Update / rollback | Managed isolated internal PyYAML runtime staging and prior runtime reactivation | No general package update, binary restoration, or repair of external edits |
| Dynamic selection | Not implemented for third-party tooling | Fixed internal reader dispatch by local artifact kind; no target-specific selection |
| Installer | Internal runtime wheel provisioner only | Not implemented for third-party tooling; no security-tool provisioning |
| Burp MCP | Not connected; sanitized declaration review available | No live invocation, configuration changes or connection verification |
| Tooling knowledge | Author synthesis | Independent Level 4 review and model evaluation outstanding |
| Workflow integration | Dry-run phase planner and executable offline review workflow | Fixed internal readers only; no active workflow dispatch |

No live tool or native host compatibility claim is made. No component is counted as
complete merely because a schema or a placeholder exists. Existing contract-only
integration entries remain unchanged. Offline tests are not AI reasoning benchmarks.
