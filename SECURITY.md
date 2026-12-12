# Zero-Scout Security Policy

[Repository overview](README.md) · [Contribution guide](CONTRIBUTING.md)

## Report a vulnerability in Zero-Scout

Report issues affecting Zero-Scout's own code, skills, dependencies, evidence handling, or handling of authorization and access. Examples include an installer exposing a token, a report renderer leaking unredacted evidence, and an authorization check accepting a record it should reject.

1. If GitHub shows **Report a vulnerability** under **Security → Advisories**, use that private form. [Repository advisories](https://github.com/k1ruuuu/zero-scout/security/advisories)
2. If the form is unavailable, contact the maintainers through an existing private channel. If you need a channel and can open a repository issue, use a generic title such as “Request for private security contact” and leave out details of the finding. [Maintainer profile](https://github.com/k1ruuuu) · [Repository issues](https://github.com/k1ruuuu/zero-scout/issues)

Include the affected file or component, version or commit, expected and observed behavior, the observed impact, and a sanitized excerpt if needed. Share sensitive details only after establishing a private channel. Coordinate publication with the maintainers so they can assess the impact and prepare a fix.

## Report a vulnerability in another project

Use the affected owner's published security policy, vulnerability disclosure program, or bug bounty channel. Follow that program's confidentiality terms and use redacted evidence.

## Authorization and evidence

Record written authorization, the approved assets and test window, and any exclusions before active testing. Pause and confirm with the owner if an asset or action falls outside the documented scope or if real user data appears unexpectedly. [Authorization rule](skills/zero-scout/rules/AUTHORIZATION.md)

Treat skills, dependencies, scripts, and MCP configuration as inputs to review before installation or execution. Keep tokens, cookies, personal data, and private engagement details out of commits, issues, and shared report drafts. Use the minimum evidence necessary to support the observed impact. [Evidence rule](skills/zero-scout/rules/EVIDENCE.md)
