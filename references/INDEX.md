---
id: zs.ref.index
name: reference-index
version: 0.1.0
canonical_source: true
---

# Reference Index

Deep knowledge lives here so `SKILL.md` stays lean. Load a reference only when the
current step needs it. A reference never decides scope or severity on its own.

## Available now

| ID | Topic | Load when |
|---|---|---|
| `zs.ref.glossary` | Shared vocabulary | Reading or writing any finding |
| `zs.rules.authorization` | Written scope and stop conditions | Before active testing |
| `zs.rules.validation` | Seven-question gate | Before reporting |
| `zs.rules.evidence` | Capture and redaction | While collecting proof |
| `zs.rules.scope-triage` | Ownership and name-collision checks | Before accepting any discovered asset |
| `zs.phase.recon` | Reconnaissance methodology | Running P02 |
| `zs.ref.recon.taxonomy` | Asset classes and required fields | Building an asset inventory |
| `zs.ref.recon.sources` | Passive source categories and limits | Expanding seeds from public data |
| `zs.rules.active-safety` | Safe active probing and stop conditions | Before the first active request |
| `zs.phase.enumeration` | Enumeration methodology | Running P03 |
| `zs.ref.enum.surface-map` | Surface classes and required fields | Building a surface map |
| `zs.ref.enum.rate-limits` | Request budget and stop thresholds | Planning active observation |
| `zs.rules.hypothesis-discipline` | Hypothesis labels and kill criteria | Before proposing a candidate |
| `zs.phase.vuln-research` | Vulnerability research methodology | Running P04 |
| `zs.ref.vuln.index` | Surface-to-class routing | Choosing candidate classes |
| `zs.ref.vuln.web` | Web application class playbook | Testing web surfaces |
| `zs.ref.vuln.network` | Network/Internet class playbook | Testing host and service surfaces |
| `zs.ref.vuln.mobile` | Android/iOS class playbook | Testing app surfaces |
| `zs.ref.vuln.iot` | IoT class playbook | Testing device surfaces |
| `zs.ref.vuln.nday` | N-day and zero-day advisory methodology (research/) | Reviewing advisory applicability |
| `zs.ref.vuln.auth-session` | Authentication and session playbook | Testing session lifecycle |
| `zs.ref.vuln.authz-idor` | Authorization and IDOR playbook | Comparing owned user or tenant contexts |
| `zs.ref.vuln.business-logic` | Business logic playbook | Testing price, coupon and workflow invariants |
| `zs.ref.vuln.api` | API security playbook | Testing GraphQL, REST and deprecated versions |
| `zs.ref.vuln.cloud` | Cloud and infrastructure playbook | Testing storage, metadata and orchestration |
| `zs.ref.vuln.race` | Race condition playbook | Testing single-use and idempotency controls |
| `zs.ref.vuln.crypto` | Cryptographic implementation playbook | Reviewing token and cipher handling |
| `zs.ref.vuln.deserialization` | Deserialization playbook | Reviewing object loaders and XML parsers |
| `zs.ref.vuln.xxe` | XML parser security | Reviewing XML parser configuration |
| `zs.ref.vuln.supply-chain` | Supply chain playbook | Reviewing dependencies and CI artifacts |
| `zs.rules.adaptive-strategy` | Failure classification and pivot rules | After a hypothesis fails |
| `zs.ref.research.adaptive` | Decision order and anti-patterns | Choosing the next research branch |
| `zs.ref.taxonomy.registry` | Canonical class registry with CWE hints | Naming a candidate class |
| `zs.ref.taxonomy.aliases` | Alias-to-class routing | Resolving IDOR/BOLA/BAC terminology |
| `zs.ref.taxonomy.cwe` | CWE to class mapping | Crosswalking taxonomy without assuming identity |
| `zs.ref.taxonomy.providers` | Provider identity and hierarchy mapping | Reviewing AWS/Azure/GCP/K8s/mobile context |
| `zs.ref.taxonomy.frameworks` | Version-sensitive framework controls | Auditing a pinned framework version |
| `zs.ref.foundaries.boundaries` | Boundary classes and evidence standard | Naming the boundary in a candidate |
| `zs.ref.foundations.trust` | Principals, assets, controls and assumptions | Building a trust model |
| `zs.ref.foundations.threat-model` | Ranked hypothesis method | Choosing what to test next |
| `zs.ref.foundations.invariants` | Conditions that must hold across operations | Writing impact as an invariant breach |
| `zs.ref.foundations.evidence` | Evidence quality ladder | Deciding if proof is sufficient |
| `zs.ref.standards.sources` | Verifiable external standards catalog | Citing CWE/OWASP/NIST/NVD/GHSA |
| `zs.ref.standards.coverage` | Playbook to standard coverage map | Reviewing depth targets |
| `zs.ref.standards.playbook` | Fifteen-section playbook standard | Authoring or reviewing a playbook |
| `zs.ref.research.advisory` | Advisory applicability analysis | Handling CVE and patch status |
| `zs.ref.correlation.method` | Parallel branch correlation | Merging P04 candidates with P05 leads |
| `zs.ref.graph.attack-surface` | Static attack surface graph | Finding coverage gaps and provenance |
| `zs.ref.platforms.root` | Platform directory guide | Selecting Android/iOS/container/cloud context |
| `zs.ref.frameworks.root` | Framework directory guide | Loading stack-specific source context |
| `zs.ref.remediation.root` | Root-cause remediation structure | Writing remediation sections |
| `zs.ref.case-studies.root` | Synthetic case study template | Adding lab examples |
| `zs.ref.platform.android` | Android context | Reviewing Android apps |
| `zs.ref.platform.ios` | iOS context | Reviewing iOS apps |
| `zs.ref.platform.containers` | Container context | Reviewing container workloads |
| `zs.ref.platform.cloud` | Cloud context | Reviewing cloud resources |
| `zs.ref.framework.python` | Python context | Auditing Python services |
| `zs.ref.framework.javascript` | JavaScript context | Auditing JS/TS services |
| `zs.ref.framework.php` | PHP context | Auditing PHP services |
| `zs.ref.framework.golang` | Go context | Auditing Go services |
| `zs.ref.framework.java` | Java context | Auditing Java services |
| `zs.ref.framework.dotnet` | .NET context | Auditing .NET services |
| `zs.rules.source-evidence` | Commit pinning and reachability evidence | Recording a source lead |
| `zs.phase.source-audit` | Source auditing methodology | Running P05 |
| `zs.ref.audit.reachability` | Entry points, call paths, and gating | Verifying a source lead |
| `zs.ref.audit.patterns` | Python/TypeScript/Go/Bash patterns | Searching a pinned repository |
| `zs.rules.poc-discipline` | Minimal, clean-state, repeatable PoCs | Designing a PoC |
| `zs.phase.exploit-validation` | Validation methodology | Running P06 |
| `zs.ref.validation.poc` | Clean-state reproduction design | Building a minimal PoC |
| `zs.ref.validation.impact` | Boundary and impact evidence | Proving real impact |
| `zs.rules.post-exploitation-scope` | Separate grant and prohibitions | Considering post-validation access |
| `zs.phase.maintaining-access` | Optional access governance | Running P07 |
| `zs.ref.postex.governance` | Roles, lifecycle, and audit trail | Recording an access session |
| `zs.rules.cleanup-integrity` | Allowed cleanup and prohibited tampering | Removing tester-created artifacts |
| `zs.phase.cleanup-verification` | Optional cleanup methodology | Running P08 |
| `zs.ref.cleanup.verification` | Verification and owner sign-off | Proving cleanup is complete |
| `zs.rules.submission-gate` | Scope, duplicate, and evidence gate | Before marking ready to submit |
| `zs.phase.bug-bounty` | Bug bounty workflow methodology | Running P09 |
| `zs.ref.bounty.triage` | Scope, exclusions, and safe harbor | Checking program eligibility |
| `zs.ref.bounty.duplicate` | Root-cause duplicate comparison | Reviewing uniqueness |
| `zs.ref.bounty.checklist` | Pre-submission verification | Preparing P10 handoff |
| `zs.rules.report-quality` | Factual tone, redaction, placeholder audit | Drafting any report |
| `zs.phase.reporting` | Report generation methodology | Running P10 |
| `zs.ref.reporting.style` | Impact-first structure and title formula | Formatting a finding report |
| `zs.ref.reporting.severity` | Evidence-backed severity and downgrade counters | Defending severity |

## Planned (not yet written)

None. All phase references P01-P10 are now available.

## Security control assurance

| ID | Purpose |
|---|---|
| `zs.ref.controls.index` | Security Control Assurance |
| `zs.ref.controls.waf` | WAF Architecture and Compensating Controls |
| `zs.ref.controls.interpretation` | Parser Consistency, Input Validation and Output Controls |
| `zs.ref.controls.evidence` | Control Effectiveness, Response Analysis and Evidence Quality |
| `zs.ref.controls.platform` | Mobile, Network and Cloud Protection Assurance |
| `zs.ref.controls.lifecycle` | Firmware, Supply Chain, Identity and Concurrency Control Assurance |
| `zs.ref.controls.cases` | Synthetic Control Assurance Cases |

## Tooling assurance

| ID | Purpose |
|---|---|
| `zs.ref.tooling.review` | Online inventory, provenance, compatibility evidence and connector governance |

## Evidence review evaluation

| ID | Purpose |
|---|---|
| `zs.ref.case-studies.evaluation` | Online synthetic decision scoring and independent review protocol |

## Defensive assurance playbooks (130 additional topics)

Load only when reviewing an owner-provided artifact relevant to its control. Level 4 is a target, not a verified rating. These references do not add automated research routing or authorize external activity.

| ID | Topic | Context |
|---|---|---|
| `zs.ref.vuln.assurance-cwe-20` | Input validation | input-numeric; review pending |
| `zs.ref.vuln.assurance-cwe-1284` | Quantity validation | input-numeric; review pending |
| `zs.ref.vuln.assurance-cwe-1285` | Index validation | input-numeric; review pending |
| `zs.ref.vuln.assurance-cwe-1286` | Syntactic validation | input-numeric; review pending |
| `zs.ref.vuln.assurance-cwe-190` | Integer overflow | input-numeric; review pending |
| `zs.ref.vuln.assurance-cwe-191` | Integer underflow | input-numeric; review pending |
| `zs.ref.vuln.assurance-cwe-195` | Signed-to-unsigned conversion | input-numeric; review pending |
| `zs.ref.vuln.assurance-cwe-197` | Numeric truncation | input-numeric; review pending |
| `zs.ref.vuln.assurance-cwe-369` | Divide by zero | input-numeric; review pending |
| `zs.ref.vuln.assurance-cwe-681` | Incorrect numeric conversion | input-numeric; review pending |
| `zs.ref.vuln.assurance-cwe-125` | Out-of-bounds read | memory-resource; review pending |
| `zs.ref.vuln.assurance-cwe-787` | Out-of-bounds write | memory-resource; review pending |
| `zs.ref.vuln.assurance-cwe-416` | Use after free | memory-resource; review pending |
| `zs.ref.vuln.assurance-cwe-415` | Double free | memory-resource; review pending |
| `zs.ref.vuln.assurance-cwe-476` | NULL pointer dereference | memory-resource; review pending |
| `zs.ref.vuln.assurance-cwe-457` | Uninitialized variable | memory-resource; review pending |
| `zs.ref.vuln.assurance-cwe-401` | Memory leak | memory-resource; review pending |
| `zs.ref.vuln.assurance-cwe-772` | Missing resource release | memory-resource; review pending |
| `zs.ref.vuln.assurance-cwe-674` | Uncontrolled recursion | memory-resource; review pending |
| `zs.ref.vuln.assurance-cwe-400` | Uncontrolled resource consumption | memory-resource; review pending |
| `zs.ref.vuln.assurance-cwe-306` | Missing authentication | identity-session; review pending |
| `zs.ref.vuln.assurance-cwe-287` | Improper authentication | identity-session; review pending |
| `zs.ref.vuln.assurance-cwe-521` | Weak password requirements | identity-session; review pending |
| `zs.ref.vuln.assurance-cwe-916` | Insufficient password hashing effort | identity-session; review pending |
| `zs.ref.vuln.assurance-cwe-307` | Unrestricted authentication attempts | identity-session; review pending |
| `zs.ref.vuln.assurance-cwe-640` | Weak account recovery | identity-session; review pending |
| `zs.ref.vuln.assurance-cwe-384` | Session fixation | identity-session; review pending |
| `zs.ref.vuln.assurance-cwe-1464` | Insufficient session invalidation | identity-session; review pending |
| `zs.ref.vuln.assurance-cwe-614` | Missing Secure cookie attribute | identity-session; review pending |
| `zs.ref.vuln.assurance-cwe-1004` | Missing HttpOnly cookie attribute | identity-session; review pending |
| `zs.ref.vuln.assurance-cwe-862` | Missing authorization | access-control; review pending |
| `zs.ref.vuln.assurance-cwe-863` | Incorrect authorization | access-control; review pending |
| `zs.ref.vuln.assurance-cwe-284` | Improper access control | access-control; review pending |
| `zs.ref.vuln.assurance-cwe-269` | Improper privilege management | access-control; review pending |
| `zs.ref.vuln.assurance-cwe-250` | Execution with unnecessary privileges | access-control; review pending |
| `zs.ref.vuln.assurance-cwe-276` | Incorrect default permissions | access-control; review pending |
| `zs.ref.vuln.assurance-cwe-732` | Incorrect permission assignment | access-control; review pending |
| `zs.ref.vuln.assurance-cwe-285` | Authorization policy coverage | access-control; review pending |
| `zs.ref.vuln.assurance-cwe-639` | Object authorization by user-controlled key | access-control; review pending |
| `zs.ref.vuln.assurance-cwe-668` | Exposure to wrong sphere | access-control; review pending |
| `zs.ref.vuln.assurance-cwe-200` | Sensitive information exposure | privacy-data; review pending |
| `zs.ref.vuln.assurance-cwe-209` | Sensitive error messages | privacy-data; review pending |
| `zs.ref.vuln.assurance-cwe-532` | Sensitive information in logs | privacy-data; review pending |
| `zs.ref.vuln.assurance-cwe-312` | Cleartext storage | privacy-data; review pending |
| `zs.ref.vuln.assurance-cwe-319` | Cleartext transmission | privacy-data; review pending |
| `zs.ref.vuln.assurance-cwe-359` | Exposure of private personal information | privacy-data; review pending |
| `zs.ref.vuln.assurance-cwe-922` | Insecure storage of sensitive information | privacy-data; review pending |
| `zs.ref.vuln.assurance-cwe-226` | Sensitive data remaining in reused resources | privacy-data; review pending |
| `zs.ref.vuln.assurance-cwe-212` | Failure to remove sensitive information | privacy-data; review pending |
| `zs.ref.vuln.assurance-cwe-1236` | Spreadsheet formula interpretation | privacy-data; review pending |
| `zs.ref.vuln.assurance-cwe-327` | Risky cryptographic algorithm | crypto-trust; review pending |
| `zs.ref.vuln.assurance-cwe-326` | Inadequate encryption strength | crypto-trust; review pending |
| `zs.ref.vuln.assurance-cwe-330` | Insufficient randomness | crypto-trust; review pending |
| `zs.ref.vuln.assurance-cwe-338` | Weak pseudorandom generator | crypto-trust; review pending |
| `zs.ref.vuln.assurance-cwe-321` | Hard-coded cryptographic key | crypto-trust; review pending |
| `zs.ref.vuln.assurance-cwe-320` | Key management errors | crypto-trust; review pending |
| `zs.ref.vuln.assurance-cwe-329` | Nonrandom IV in CBC mode | crypto-trust; review pending |
| `zs.ref.vuln.assurance-cwe-347` | Improper signature verification | crypto-trust; review pending |
| `zs.ref.vuln.assurance-cwe-295` | Improper certificate validation | crypto-trust; review pending |
| `zs.ref.vuln.assurance-cwe-354` | Improper integrity check | crypto-trust; review pending |
| `zs.ref.vuln.assurance-cwe-362` | Race condition | lifecycle; review pending |
| `zs.ref.vuln.assurance-cwe-367` | Time-of-check time-of-use | lifecycle; review pending |
| `zs.ref.vuln.assurance-cwe-667` | Improper locking | lifecycle; review pending |
| `zs.ref.vuln.assurance-cwe-833` | Deadlock | lifecycle; review pending |
| `zs.ref.vuln.assurance-cwe-821` | Incorrect synchronization | lifecycle; review pending |
| `zs.ref.vuln.assurance-cwe-665` | Improper initialization | lifecycle; review pending |
| `zs.ref.vuln.assurance-cwe-666` | Operation on resource in wrong phase | lifecycle; review pending |
| `zs.ref.vuln.assurance-cwe-841` | Improper workflow enforcement | lifecycle; review pending |
| `zs.ref.vuln.assurance-cwe-703` | Improper handling of exceptional conditions | lifecycle; review pending |
| `zs.ref.vuln.assurance-cwe-754` | Improper check for unusual conditions | lifecycle; review pending |
| `zs.ref.vuln.assurance-cwe-494` | Download without integrity verification | supply-config; review pending |
| `zs.ref.vuln.assurance-cwe-829` | Untrusted control sphere inclusion | supply-config; review pending |
| `zs.ref.vuln.assurance-cwe-1104` | Unmaintained third-party components | supply-config; review pending |
| `zs.ref.vuln.assurance-cwe-1357` | Reliance on insufficiently trustworthy component | supply-config; review pending |
| `zs.ref.vuln.assurance-cwe-798` | Hard-coded credentials | supply-config; review pending |
| `zs.ref.vuln.assurance-cwe-1188` | Insecure default initialization | supply-config; review pending |
| `zs.ref.vuln.assurance-cwe-489` | Active debug code | supply-config; review pending |
| `zs.ref.vuln.assurance-cwe-530` | Exposure of backup file | supply-config; review pending |
| `zs.ref.vuln.assurance-cwe-353` | Missing integrity support | supply-config; review pending |
| `zs.ref.vuln.assurance-cwe-693` | Protection mechanism failure | supply-config; review pending |
| `zs.ref.vuln.assurance-web-contextual-output` | Contextual output encoding | web; review pending |
| `zs.ref.vuln.assurance-web-content-security-policy` | Content Security Policy assurance | web; review pending |
| `zs.ref.vuln.assurance-web-csrf-controls` | CSRF protection assurance | web; review pending |
| `zs.ref.vuln.assurance-web-cors-policy` | Cross-origin access policy | web; review pending |
| `zs.ref.vuln.assurance-web-frame-policy` | Framing and clickjacking controls | web; review pending |
| `zs.ref.vuln.assurance-web-cache-privacy` | HTTP cache privacy | web; review pending |
| `zs.ref.vuln.assurance-web-redirect-policy` | Redirect destination assurance | web; review pending |
| `zs.ref.vuln.assurance-web-upload-storage` | Upload storage isolation | web; review pending |
| `zs.ref.vuln.assurance-web-security-header-lifecycle` | Security header lifecycle | web; review pending |
| `zs.ref.vuln.assurance-web-template-trust` | Template trust separation | web; review pending |
| `zs.ref.vuln.assurance-api-object-policy` | API object policy assurance | api; review pending |
| `zs.ref.vuln.assurance-api-auth-token-lifecycle` | API token lifecycle | api; review pending |
| `zs.ref.vuln.assurance-api-property-policy` | API property-level authorization | api; review pending |
| `zs.ref.vuln.assurance-api-resource-budget` | API resource budget | api; review pending |
| `zs.ref.vuln.assurance-api-function-policy` | API function-level authorization | api; review pending |
| `zs.ref.vuln.assurance-api-business-flow` | Sensitive API business-flow governance | api; review pending |
| `zs.ref.vuln.assurance-api-outbound-policy` | API outbound destination policy | api; review pending |
| `zs.ref.vuln.assurance-api-configuration-baseline` | API configuration baseline | api; review pending |
| `zs.ref.vuln.assurance-api-inventory-lifecycle` | API inventory lifecycle | api; review pending |
| `zs.ref.vuln.assurance-api-upstream-trust` | API upstream response trust | api; review pending |
| `zs.ref.vuln.assurance-network-segment-policy` | Network segmentation assurance | network; review pending |
| `zs.ref.vuln.assurance-network-firewall-rule-lifecycle` | Firewall rule lifecycle | network; review pending |
| `zs.ref.vuln.assurance-network-tls-policy` | TLS protocol configuration | network; review pending |
| `zs.ref.vuln.assurance-network-management-plane` | Management plane isolation | network; review pending |
| `zs.ref.vuln.assurance-network-wireless-policy` | Wireless access security | network; review pending |
| `zs.ref.vuln.assurance-network-dns-resolver-policy` | DNS resolver governance | network; review pending |
| `zs.ref.vuln.assurance-network-remote-access-policy` | Remote access governance | network; review pending |
| `zs.ref.vuln.assurance-network-network-telemetry` | Network telemetry protection | network; review pending |
| `zs.ref.vuln.assurance-network-network-availability` | Network availability controls | network; review pending |
| `zs.ref.vuln.assurance-network-network-config-drift` | Network configuration drift | network; review pending |
| `zs.ref.vuln.assurance-iot-device-identity` | Device identity assurance | iot; review pending |
| `zs.ref.vuln.assurance-iot-device-configuration` | Device configuration control | iot; review pending |
| `zs.ref.vuln.assurance-iot-device-data-protection` | Device data protection | iot; review pending |
| `zs.ref.vuln.assurance-iot-interface-access` | Device interface access | iot; review pending |
| `zs.ref.vuln.assurance-iot-firmware-update` | Firmware update authenticity | iot; review pending |
| `zs.ref.vuln.assurance-iot-device-security-state` | Device cybersecurity state awareness | iot; review pending |
| `zs.ref.vuln.assurance-iot-device-retirement` | Device retirement and data removal | iot; review pending |
| `zs.ref.vuln.assurance-iot-device-recovery` | Secure recovery state | iot; review pending |
| `zs.ref.vuln.assurance-iot-device-fleet-ownership` | Fleet ownership transfer | iot; review pending |
| `zs.ref.vuln.assurance-iot-device-support` | Device security support lifecycle | iot; review pending |
| `zs.ref.vuln.assurance-mobile-private-storage` | Mobile private storage | mobile; review pending |
| `zs.ref.vuln.assurance-mobile-backup-privacy` | Mobile backup privacy | mobile; review pending |
| `zs.ref.vuln.assurance-mobile-platform-keystore` | Mobile key storage | mobile; review pending |
| `zs.ref.vuln.assurance-mobile-mobile-auth-state` | Mobile authentication state | mobile; review pending |
| `zs.ref.vuln.assurance-mobile-mobile-transport` | Mobile secure transport | mobile; review pending |
| `zs.ref.vuln.assurance-mobile-component-exposure` | Mobile component access | mobile; review pending |
| `zs.ref.vuln.assurance-mobile-deep-link-trust` | Mobile deep-link trust | mobile; review pending |
| `zs.ref.vuln.assurance-mobile-webview-policy` | Mobile WebView policy | mobile; review pending |
| `zs.ref.vuln.assurance-mobile-mobile-release-integrity` | Mobile release integrity | mobile; review pending |
| `zs.ref.vuln.assurance-mobile-mobile-data-minimization` | Mobile privacy and permissions | mobile; review pending |
