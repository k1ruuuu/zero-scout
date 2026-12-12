---
id: zs.ref.platform.ios
name: ios-context
version: 0.1.0
canonical_source: true
---

# iOS Context

Load with `zs.ref.vuln.mobile`.

- Entitlements, app sandbox, Keychain and universal links.
- ATS and pinning are trust decisions; absence alone is not a finding.
- Local data exposure can be a valid boundary crossing.

## Security architecture

App signing, entitlements and sandboxing define application capabilities. App Groups and Keychain access groups permit intentional data sharing; assess the documented group membership and purpose rather than treating sharing as inherently unsafe. Universal Links establish a domain association, not permission to perform an authenticated operation.

## Data and transport controls

Choose Data Protection and Keychain accessibility classes appropriate to lock state and background work. Minimize sensitive data in logs, pasteboards, notifications and backups. Use platform TLS validation and ATS; exceptions require justification and release-specific review. Pinning is optional defense in depth depending on the threat model, and requires a planned certificate rotation strategy.

## Review evidence and regression

Identify the signed build, device OS and effective entitlements. Review the owner-provided associated-domain and storage policy. Local synthetic tests should check intended sharing, denied sharing, link handling and application state transitions. A local confidentiality or authorization boundary is sufficient when supported by evidence; no backend impact is required.

## References

- [Apple Platform Security](https://support.apple.com/guide/security/welcome/web)
- [OWASP MASVS](https://mas.owasp.org/MASVS/)
