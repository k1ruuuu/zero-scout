# Host Compatibility

Use the [installation guide](INSTALL.md) to register the portable local-review skill in your host. It lists the discovery paths and invocation syntax for Claude Code, Codex CLI, OpenCode, Hermes Agent, Google Antigravity, Gemini CLI, and GitHub Copilot CLI. Follow the [first-run example](USAGE.md#use-the-installed-skill) to confirm discovery in the workspace.

The [canonical skill](../skills/zero-scout/SKILL.md) and [manifest](../manifest.yaml) document Zero-Scout's broader project methodology. Resolve its companion paths from the checkout root.

The repository checks verify the canonical skill and registry. The optional host
smoke tests require an externally configured installation and operator-supplied
commands. Set `ZS_HOST_LIVE_TESTS=1` and `ZS_HOST_<HOST>_CMD` to check discovery,
or `ZS_HOST_<HOST>_AUTH_CMD` to check whether the host reports the authorization rule.
These probes do not establish end-to-end workflow compliance.
