---
id: zs.ref.platform.android
name: android-context
version: 0.1.0
canonical_source: true
---

# Android Context

Load with `zs.ref.vuln.mobile`.

- Exported components, permissions, content providers and implicit intents.
- Local storage, logs, clipboard and WebView bridge exposure.
- Local findings do not require a server-side boundary.

## Security architecture

Android app isolation depends on UID, sandbox policy, component visibility and permissions. Export only intentional IPC entry points, check caller access where data is shared, constrain provider URI grants, and keep internal activity/service functionality private. Android App Links associate a domain with an application; association alone does not authorize an in-app action.

## Data protection

Classify stored data and its retention requirements. Use app-private storage by default and Android Keystore for supported key management. Backup policy, logs, clipboard and notifications can expose data independently of filesystem encryption. Release builds should avoid diagnostic data and unnecessary permissions.

## Review evidence and regression

Record package version, signing identity, target API, effective release manifest and device OS. Review owner-supplied configuration and local synthetic fixtures. Compare permitted versus denied IPC, expected data protection and valid link handling in local application tests. Do not interpret access on a rooted device as a normal sandbox failure without a documented threat model.

## References

- [Android security checklist](https://developer.android.com/privacy-and-security/security-tips)
- [Permission-based access control to exported components](https://developer.android.com/privacy-and-security/risks/access-control-to-exported-components)
