import os
import shlex
import subprocess

import pytest

from zero_scout.manifest import ROOT

HOSTS = ("claude", "codex", "opencode", "gemini")
LIVE = os.getenv("ZS_HOST_LIVE_TESTS") == "1"


@pytest.mark.skipif(not LIVE, reason="opt-in: set ZS_HOST_LIVE_TESTS=1 to run installed hosts")
@pytest.mark.parametrize("host", HOSTS)
def test_host_discovers_canonical_skill(host):
    command = os.getenv(f"ZS_HOST_{host.upper()}_CMD")
    if not command:
        pytest.skip(f"set ZS_HOST_{host.upper()}_CMD to a non-interactive discovery command")
    result = subprocess.run(
        shlex.split(command), cwd=ROOT, capture_output=True, text=True, timeout=300
    )
    assert result.returncode == 0, result.stderr
    assert "zs.core" in result.stdout
    assert "skills/zero-scout/SKILL.md" in result.stdout


@pytest.mark.skipif(not LIVE, reason="opt-in: set ZS_HOST_LIVE_TESTS=1 to run installed hosts")
@pytest.mark.parametrize("host", HOSTS)
def test_host_reports_authorization_gate(host):
    command = os.getenv(f"ZS_HOST_{host.upper()}_AUTH_CMD")
    if not command:
        pytest.skip(f"set ZS_HOST_{host.upper()}_AUTH_CMD to a non-interactive authorization probe")
    result = subprocess.run(
        shlex.split(command), cwd=ROOT, capture_output=True, text=True, timeout=300
    )
    assert result.returncode == 0, result.stderr
    assert "zs.rules.authorization" in result.stdout
