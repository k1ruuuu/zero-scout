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

## Domain-specific assurance studies (50, Level 4 target)

These studies with documented public cases supplement the fifteen parent playbooks; independent technical review remains outstanding. Select one relevant control study rather than loading the whole library.

| ID | Topic |
|---|---|
| `zs.ref.vuln.deep.web.output-encoding` | Cross-site scripting and context-aware output encoding |
| `zs.ref.vuln.deep.web.query-parameterization` | SQL injection and query parameterization |
| `zs.ref.vuln.deep.web.csrf` | Cross-site request forgery and transaction intent |
| `zs.ref.vuln.deep.web.frame-policy` | Clickjacking and framing policy |
| `zs.ref.vuln.deep.web.cors` | Cross-origin resource sharing misconfiguration |
| `zs.ref.vuln.deep.web.file-upload` | Unsafe file handling and upload governance |
| `zs.ref.vuln.deep.web.csp` | Content Security Policy configuration gaps |
| `zs.ref.vuln.deep.web.browser-cache` | Sensitive browser and service-worker cache retention |
| `zs.ref.vuln.deep.web.error-disclosure` | Verbose errors and diagnostic data disclosure |
| `zs.ref.vuln.deep.web.logging-redaction` | Sensitive data exposure through application logs |
| `zs.ref.vuln.deep.api.object-authorization` | Broken object-level authorization |
| `zs.ref.vuln.deep.api.authentication` | Broken API authentication |
| `zs.ref.vuln.deep.api.property-authorization` | Broken object property-level authorization |
| `zs.ref.vuln.deep.api.resource-budget` | Unrestricted API resource consumption |
| `zs.ref.vuln.deep.api.function-authorization` | Broken function-level authorization |
| `zs.ref.vuln.deep.api.business-flow` | Sensitive business flow governance |
| `zs.ref.vuln.deep.api.outbound-request-policy` | Server-side outbound request trust boundary |
| `zs.ref.vuln.deep.api.configuration` | API security misconfiguration |
| `zs.ref.vuln.deep.api.inventory` | API inventory and version lifecycle |
| `zs.ref.vuln.deep.api.upstream-trust` | Unsafe consumption of external APIs |
| `zs.ref.vuln.deep.network.segmentation` | Network segmentation policy gaps |
| `zs.ref.vuln.deep.network.management-plane` | Exposed management plane |
| `zs.ref.vuln.deep.network.unused-services` | Unnecessary network services and bindings |
| `zs.ref.vuln.deep.network.tls-policy` | Weak TLS and DTLS policy |
| `zs.ref.vuln.deep.network.dnssec` | DNSSEC validation assurance |
| `zs.ref.vuln.deep.network.time-integrity` | Network time authentication |
| `zs.ref.vuln.deep.network.source-validation` | IP source validation policy |
| `zs.ref.vuln.deep.network.route-policy` | Routing announcement policy integrity |
| `zs.ref.vuln.deep.network.network-audit` | Network audit log and time integrity |
| `zs.ref.vuln.deep.network.admin-identity` | Network administrator identity and privilege separation |
| `zs.ref.vuln.deep.iot.device-identity` | Device identity lifecycle and uniqueness |
| `zs.ref.vuln.deep.iot.config-authorization` | Unauthorized IoT configuration change |
| `zs.ref.vuln.deep.iot.interface-access` | Unrestricted device interface access |
| `zs.ref.vuln.deep.iot.credential-provisioning` | IoT credential provisioning and revocation |
| `zs.ref.vuln.deep.iot.stored-data` | IoT stored-data protection gaps |
| `zs.ref.vuln.deep.iot.communications` | IoT communications confidentiality and integrity |
| `zs.ref.vuln.deep.iot.update-integrity` | Firmware update authenticity and integrity |
| `zs.ref.vuln.deep.iot.update-lifecycle` | Unsupported firmware and update lifecycle |
| `zs.ref.vuln.deep.iot.state-awareness` | IoT security state and audit visibility |
| `zs.ref.vuln.deep.iot.secure-recovery` | IoT secure failure and recovery state |
| `zs.ref.vuln.deep.mobile.private-storage` | Sensitive mobile data storage |
| `zs.ref.vuln.deep.mobile.unintended-leakage` | Unintended mobile data leakage |
| `zs.ref.vuln.deep.mobile.local-auth` | Weak mobile local authentication design |
| `zs.ref.vuln.deep.mobile.remote-auth` | Mobile remote identity and authorization |
| `zs.ref.vuln.deep.mobile.transport` | Mobile transport security |
| `zs.ref.vuln.deep.mobile.identity-pinning` | Mobile endpoint identity pinning lifecycle |
| `zs.ref.vuln.deep.mobile.ipc` | Mobile inter-process communication authorization |
| `zs.ref.vuln.deep.mobile.webview` | Mobile WebView trust and content policy |
| `zs.ref.vuln.deep.mobile.ui-privacy` | Mobile user-interface privacy exposure |
| `zs.ref.vuln.deep.mobile.data-minimization` | Mobile excessive data collection and permissions |

## CWE-focused defensive studies (80, Level 4 target)

Source-informed studies based on MITRE CWE 5.0 and documented CVEs, awaiting independent technical review. This catalog is separate from the 50 domain studies; some control and root-cause concepts are related rather than independent vulnerability classes.

| ID | Topic |
|---|---|
| `zs.ref.vuln.cwe.1284` | CWE-1284: Quantity validation |
| `zs.ref.vuln.cwe.1285` | CWE-1285: Index, position and offset validation |
| `zs.ref.vuln.cwe.1286` | CWE-1286: Syntactic input validation |
| `zs.ref.vuln.cwe.1287` | CWE-1287: Input type validation |
| `zs.ref.vuln.cwe.1288` | CWE-1288: Cross-field input consistency |
| `zs.ref.vuln.cwe.129` | CWE-129: Array index validation |
| `zs.ref.vuln.cwe.190` | CWE-190: Integer overflow and wraparound |
| `zs.ref.vuln.cwe.191` | CWE-191: Integer underflow |
| `zs.ref.vuln.cwe.681` | CWE-681: Incorrect numeric conversion |
| `zs.ref.vuln.cwe.704` | CWE-704: Incorrect type conversion or cast |
| `zs.ref.vuln.cwe.125` | CWE-125: Out-of-bounds read |
| `zs.ref.vuln.cwe.787` | CWE-787: Out-of-bounds write |
| `zs.ref.vuln.cwe.416` | CWE-416: Use after free |
| `zs.ref.vuln.cwe.415` | CWE-415: Double free |
| `zs.ref.vuln.cwe.476` | CWE-476: Null pointer dereference |
| `zs.ref.vuln.cwe.401` | CWE-401: Memory not released after effective lifetime |
| `zs.ref.vuln.cwe.404` | CWE-404: Improper resource shutdown or release |
| `zs.ref.vuln.cwe.772` | CWE-772: Missing resource release |
| `zs.ref.vuln.cwe.789` | CWE-789: Excessive memory allocation size |
| `zs.ref.vuln.cwe.131` | CWE-131: Incorrect buffer size calculation |
| `zs.ref.vuln.cwe.307` | CWE-307: Excessive authentication attempts |
| `zs.ref.vuln.cwe.521` | CWE-521: Weak password requirements |
| `zs.ref.vuln.cwe.522` | CWE-522: Insufficient credential protection |
| `zs.ref.vuln.cwe.640` | CWE-640: Weak password recovery |
| `zs.ref.vuln.cwe.798` | CWE-798: Hard-coded credentials |
| `zs.ref.vuln.cwe.384` | CWE-384: Session fixation |
| `zs.ref.vuln.cwe.1463` | CWE-1463: Insufficient session timeout value |
| `zs.ref.vuln.cwe.1464` | CWE-1464: Improper session invalidation |
| `zs.ref.vuln.cwe.620` | CWE-620: Unverified password change |
| `zs.ref.vuln.cwe.294` | CWE-294: Authentication replay resistance |
| `zs.ref.vuln.cwe.732` | CWE-732: Incorrect critical resource permissions |
| `zs.ref.vuln.cwe.276` | CWE-276: Incorrect default installed file permissions |
| `zs.ref.vuln.cwe.250` | CWE-250: Unnecessary execution privileges |
| `zs.ref.vuln.cwe.266` | CWE-266: Incorrect privilege assignment |
| `zs.ref.vuln.cwe.267` | CWE-267: Unsafe privilege definition |
| `zs.ref.vuln.cwe.270` | CWE-270: Privilege context switching error |
| `zs.ref.vuln.cwe.281` | CWE-281: Improper preservation of permissions |
| `zs.ref.vuln.cwe.282` | CWE-282: Improper ownership management |
| `zs.ref.vuln.cwe.283` | CWE-283: Unverified ownership |
| `zs.ref.vuln.cwe.269` | CWE-269: Improper privilege management |
| `zs.ref.vuln.cwe.359` | CWE-359: Unauthorized private personal information exposure |
| `zs.ref.vuln.cwe.312` | CWE-312: Cleartext sensitive data storage |
| `zs.ref.vuln.cwe.319` | CWE-319: Cleartext sensitive data transmission |
| `zs.ref.vuln.cwe.226` | CWE-226: Sensitive information retained before resource reuse |
| `zs.ref.vuln.cwe.212` | CWE-212: Inadequate removal of sensitive information |
| `zs.ref.vuln.cwe.214` | CWE-214: Visible sensitive process invocation metadata |
| `zs.ref.vuln.cwe.497` | CWE-497: Sensitive system information exposure |
| `zs.ref.vuln.cwe.528` | CWE-528: Unauthorized core dump exposure |
| `zs.ref.vuln.cwe.530` | CWE-530: Unauthorized backup exposure |
| `zs.ref.vuln.cwe.1230` | CWE-1230: Sensitive metadata exposure |
| `zs.ref.vuln.cwe.327` | CWE-327: Broken or risky cryptographic algorithm |
| `zs.ref.vuln.cwe.326` | CWE-326: Inadequate encryption strength |
| `zs.ref.vuln.cwe.338` | CWE-338: Cryptographically weak PRNG |
| `zs.ref.vuln.cwe.329` | CWE-329: Predictable IV with CBC mode |
| `zs.ref.vuln.cwe.323` | CWE-323: Nonce and key pair reuse |
| `zs.ref.vuln.cwe.321` | CWE-321: Hard-coded cryptographic key |
| `zs.ref.vuln.cwe.324` | CWE-324: Key use beyond expiration |
| `zs.ref.vuln.cwe.347` | CWE-347: Improper cryptographic signature verification |
| `zs.ref.vuln.cwe.354` | CWE-354: Incorrect integrity-check validation |
| `zs.ref.vuln.cwe.916` | CWE-916: Insufficient password-hashing work factor |
| `zs.ref.vuln.cwe.367` | CWE-367: Time-of-check time-of-use race |
| `zs.ref.vuln.cwe.667` | CWE-667: Improper locking |
| `zs.ref.vuln.cwe.833` | CWE-833: Deadlock |
| `zs.ref.vuln.cwe.820` | CWE-820: Missing synchronization |
| `zs.ref.vuln.cwe.821` | CWE-821: Incorrect synchronization |
| `zs.ref.vuln.cwe.460` | CWE-460: Improper cleanup on exception |
| `zs.ref.vuln.cwe.459` | CWE-459: Incomplete cleanup |
| `zs.ref.vuln.cwe.754` | CWE-754: Improper exceptional-condition check |
| `zs.ref.vuln.cwe.755` | CWE-755: Improper exceptional-condition handling |
| `zs.ref.vuln.cwe.390` | CWE-390: Detected error without action |
| `zs.ref.vuln.cwe.494` | CWE-494: Downloaded code integrity and origin |
| `zs.ref.vuln.cwe.829` | CWE-829: Functionality from an untrusted control sphere |
| `zs.ref.vuln.cwe.1104` | CWE-1104: Unmaintained third-party component |
| `zs.ref.vuln.cwe.1329` | CWE-1329: Component without update capability |
| `zs.ref.vuln.cwe.1357` | CWE-1357: Insufficiently trustworthy component |
| `zs.ref.vuln.cwe.1395` | CWE-1395: Dependency with known vulnerability |
| `zs.ref.vuln.cwe.1188` | CWE-1188: Insecure resource default initialization |
| `zs.ref.vuln.cwe.489` | CWE-489: Active debug code in release |
| `zs.ref.vuln.cwe.15` | CWE-15: External control of configuration settings |
| `zs.ref.vuln.cwe.547` | CWE-547: Hard-coded security-relevant constants |
