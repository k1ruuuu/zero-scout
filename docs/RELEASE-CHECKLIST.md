# Release Checklist

- [ ] Select and add an explicit open-source license. The current `LICENSE` file is empty; do not publish a release that implies a license until the repository owner chooses one.
- [ ] Run `./scripts/checks.sh` and confirm GitHub Actions is green.
- [ ] Review all security-rule and scope changes.
- [ ] Verify the framework and schema versions follow `docs/VERSIONING.md`.
- [ ] Run host-specific discovery and behavior smoke tests for every compatibility claim.
- [ ] Confirm every tool marked `available` has an executable adapter and integration test. Contract-only tools must remain labeled as such.
- [ ] Review examples and templates for secrets, real personal data, and stale placeholders.
- [ ] Update release notes and the compatibility matrix.
