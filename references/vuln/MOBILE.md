---
id: zs.ref.vuln.mobile
name: mobile-playbook
version: 0.1.0
canonical_source: true
domain: mobile
---

# Mobile (Android / iOS) Playbook

Applies to applications you are authorized to analyze. Static inspection of a test package
is preferred; no credential reuse or real user data. Each row is a hypothesis, not a finding.

| Class | Signal from surface | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Exported component | Activity, service, or provider exported in manifest | Authorization: external app triggers internal action | Read manifest/entitlements; observe which components are exported | Exported component has no privileged capability |
| Deep link / URL scheme | Custom scheme or universal link handler | Authentication/authorization: external link reaches protected flow | Open inert test links on a controlled device | Handler validates origin and requires authenticated session |
| Hardcoded secret | Key, token, or endpoint string in package | Authentication: a live credential grants unintended access | Extract and classify locally; never authenticate with it | Value is a public identifier or already rotated/inactive |
| Insecure local storage | Plaintext file, database, or preferences | Tenant: another local app or backup can read session data | Inspect test-device storage owned by the tester | Data encrypted or sandbox-protected |
| WebView / JS bridge | WebView with exposed bridge or file access | Integrity: remote content reaches native privileged calls | Review authorized source/config; observe with inert local page | Bridge restricted to trusted origins |
| Certificate pinning / ATS | Pin set or transport exceptions | Authentication: interception changes a trust decision | Document configuration from the package | Absence of pinning alone is a hardening gap, not a finding; show a downgraded trust decision |
| Client-side authorization | Role or entitlement flags held in the app | Authorization: client flag controls server behavior | Compare server responses with different owned accounts | Server re-checks entitlements on every request |
| Logging / clipboard leakage | Sensitive value written to logs or pasteboard | Tenant: other apps or observers read the value | Observe on a controlled test device | No sensitive value emitted |
| Background service exposure | Service or receiver triggered by broadcast | Authorization: external trigger reaches privileged action | Review declared receivers and permissions | Signature-level permission required |

A package finding is a lead until a concrete boundary is demonstrated. The boundary may be
local: another app reading unprotected data, a broken sandbox/permission isolation, or a
deep link reaching a protected in-app action. A server-side boundary is not required for a
valid mobile vulnerability. P06 owns impact proof; this playbook only structures hypotheses.
