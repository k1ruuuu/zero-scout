# Platform Notes

Load only the platform directory relevant to the current surface. These files are
pointers into the canonical playbooks, not copies of their rules.

- `android/` — Android-specific component, permission, storage and WebView context.
- `ios/` — iOS-specific sandbox, entitlements, Keychain and URL scheme context.
- `containers/` — container runtime, image, orchestration and namespace context.
- `cloud/` — provider identity models, resource hierarchy and shared responsibility.
