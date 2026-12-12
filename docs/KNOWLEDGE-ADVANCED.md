# Knowledge Base: Advanced target

This update expands all 15 existing canonical playbooks or methodology references (including
the N-day/zero-day advisory guide). The original fifteen top-level sections, IDs, taxonomy
and read-only P04 / separately authorized P06 boundary are preserved. No new target
execution, scanning, payload or exploitation capability is added.

## Content changes

- Web: independent interpreters and control ownership, explicit web control matrix.
- Identity: authentication lifecycle, assurance, federation and resource-policy semantics.
- API and business: transport-specific control ownership, owner-approved invariants.
- Cryptography and race: primitive selection, key lifecycle and consistency guarantees.
- Network, mobile, IoT and cloud: platform-specific trust models and control assurance.
- XML and deserialization: parser and object reconstruction policies kept separate.
- Supply chain and advisories: release trust, provenance and applicability judgments.

Each reference now includes a mechanism-level expansion, a control/evidence/regression
matrix, and a worked synthetic evidence judgment with limitations. Sources include
ASVS 5.0.0, OWASP API Security Top 10 2023, NIST SP 800-63B-4, NIST SSDF v1.1,
RFC 8725 and RFC 9325, with provider/library documentation as appropriate.

## Verification and limits

Run `bash scripts/checks.sh`. The new content tests check section structure, control matrix
presence and minimum background detail; toy control tests demonstrate local invariants.
They do not constitute application integration testing or independent agent benchmarks.

Level 4 is the target for all 15 references, not an awarded certification. Review the
dimensions in references/standards/PLAYBOOK-STANDARD.md at a pinned commit before assigning
a level. Exact requirement mappings, complete class-by-class coverage and deployment-specific
variations still need independent expert review. No production or native host testing was
performed as part of this update. No source URL or version should be treated as proof of
compliance.
