# Host Compatibility

Open the Zero-Scout checkout in your harness and explicitly load
[`skills/zero-scout/SKILL.md`](../skills/zero-scout/SKILL.md). Use the checkout root
when resolving `manifest.yaml` and companion files. If you maintain a separate
installation, keep the skill and its companion files together and use your harness's
discovery mechanism.

The repository checks verify the canonical skill and registry. The optional host
smoke tests require an externally configured installation and operator-supplied
commands. Set `ZS_HOST_LIVE_TESTS=1` and `ZS_HOST_<HOST>_CMD` to check discovery,
or `ZS_HOST_<HOST>_AUTH_CMD` to check whether the host reports the authorization rule.
These probes do not establish end-to-end workflow compliance.
