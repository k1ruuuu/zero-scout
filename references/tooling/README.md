---
id: zs.ref.tooling.review
name: offline-tooling-assurance
version: 0.1.0
canonical_source: true
---

# Tooling assurance and evidence interpretation

## Scope

The 20-category catalog describes third-party software, not a selection or execution
policy. A category is not a vulnerability class and catalog membership grants no
permission. Treat every installed executable and every connector as an independent
trust decision. Local review is separate from active assessment; the tool engine
does not dispatch catalog commands, install catalog packages, or initiate network activity.
A separate internal-runtime provisioner manages only the repository's PyYAML dependency.

## Tool identity and environment

Distinguish an executable name, exact software release, distribution package, and
the artifact actually present on disk. Names can collide and package names vary
by ecosystem. An executable found on PATH only establishes a name lookup outcome;
it does not establish identity or safety. GUI applications, service-backed products,
libraries and compiler features need different evidence. Record unknown when a
program is not directly represented by a PATH entry.

An OS name and CPU architecture are insufficient for release compatibility.
A reviewer should account for distribution release, ABI, runtime dependencies,
license, vendor support, virtualization and resource constraints. Physical memory
reported by the host may exceed a container or process allowance. Free space on
the repository volume does not establish free space in another destination.
Do not infer universal compatibility from a platform label.

## Software provenance and lifecycle

Use an independently approved software policy and the exact distribution artifact.
Distinguish an expected digest from a digest computed over the received artifact.
Equality provides content integrity relative to the expected value; it does not
authenticate the publisher. A valid signature is meaningful only with an approved
trust policy and identity. A build provenance statement can connect artifact,
source and builder; the consumer still evaluates whether those match expectations.
A license statement describes legal terms and does not establish security quality.

| Decision | Evidence to retain | Interpretation limit |
|---|---|---|
| Identity | Exact release, distribution and owner reference | PATH presence alone is not identity |
| Compatibility | Release-specific vendor support record and environment record | A supported OS is not proof of runtime health |
| Dependencies | Reviewed dependency inventory and versions | Names alone do not establish an intact dependency |
| Integrity | Independently obtained expected digest and trust record | Equality is not publisher authentication |
| License | Exact release license record | Permission to distribute is a separate question |
| Change review | Operator approval, change history and recovery plan | Approval is not assessment authorization |
| Health | Operator-supplied local result and version context | Local result is not production or target assurance |

## Output and data handling

Tool output is untrusted input. Preserve original redacted evidence in the existing
offline review bundle when appropriate, identify its producer and version, and
avoid treating a tool's severity as a confirmed finding. The local tool review
command normalizes aggregate operator declarations only. It intentionally does
not parse scanner output or promote vulnerability candidates. Review output may
contain confidential environment information; keep it local.

## Connector governance

An MCP server may expose functions beyond the reviewer's intended operation.
The operator must independently assess its permission boundary, data handling,
version and available capabilities before deciding whether to connect it. A
successful handshake does not establish permission to use any exposed function.
Burp Suite's BApp listing describes MCP access and security configuration; its
presence in the catalog does not install, connect or authorize the extension.
Do not auto-approve targets, modify security settings or route requests through
the connector using this engine.

## Worked synthetic case

An inventory reports a PATH hit for a name. The owner's record omits its release
identity and provenance and documents a conflicting platform statement. The
correct conclusion is unresolved compatibility and unverified provenance, not
automatic replacement or execution. The review command accepts only a structured
declaration; it cannot verify the referenced source or operator statements.

## Regression and review criteria

Reject malformed fields, unknown identifiers, duplicate records and unsupported
decision values. Preserve explicit unknown and conflict states. Keep review
counts separate from catalog size; do not extrapolate reviewed entries to every
tool or platform. Test offline with synthetic records. The digest in the report
identifies the submitted record, not the underlying artifacts, and the timestamp
is not an authenticated audit log. A real host test and an independent technical
review remain necessary for any runtime compatibility claim.

## References

- [SLSA v1.1: Verifying artifacts](https://slsa.dev/spec/v1.1/verifying-artifacts), artifact consumer verification expectations.
- [NIST SP 800-218 v1.1](https://csrc.nist.gov/pubs/sp/800/218/final), software release and provenance practices.
- [PortSwigger MCP BApp listing](https://portswigger.net/bappstore/9952290f04ed4f628e624d0aa9dccebc), extension scope and permissions; exact installed release remains unverified.

This reference is an author-side synthesis and has not been independently graded
against the Advanced rubric.

## Dependency inventory and software change assessment

A bill of materials describes an inventory; it is not evidence of a complete
dependency closure or of the deployed package set. CycloneDX distinguishes
dependency graph references from component declarations. If a component has no
graph record, its dependencies may be unknown; an explicit empty list and a
missing record have different meanings. Version omissions cannot be resolved
by assuming the latest release. Changes between operator review snapshots
indicate changed declarations, not necessarily changed files or effective behavior.

Local regression should compare declared identities, missing records and
artifact provenance against the owner's release policy. Maintain separate
baseline and post-change records; an identical summary alone does not prove
that the actual binaries were restored. Retain independent release evidence.
See [CycloneDX dependency documentation](https://cyclonedx.org/use-cases/software-dependencies/)
and the [1.7 JSON reference](https://cyclonedx.org/docs/1.7/json/).

## Managed runtime versus target evidence

For internal software lifecycle review, distinguish the approved wheel digest,
the staged environment, the health observation and the active pointer. A successful
import and dependency check can support a narrow statement about the managed
runtime at review time; it cannot verify package provenance, future integrity,
or third-party application compatibility. A failed stage should leave the previous
pointer unchanged. Reactivating a prior environment is not equivalent to restoring
changed files. Compare exact Python and platform context before reactivation.

An approved offline review manifest binds the declared artifact types and content
digests. It does not authenticate the operator or provide target authorization.
The reader must treat unsupported formats as errors rather than guessing the
meaning of untrusted fields. Review results preserve unknowns and do not promote
candidate findings. Connector review declarations remain distinct from live
connection and permission tests. See [local lifecycle and review](../../docs/ZSTE-LOCAL-LIFECYCLE.md).
