import os
import shutil
import subprocess

import pytest
import yaml

from zero_scout.manifest import ROOT
from zero_scout.validate import read_text

NATIVE = os.getenv("ZS_HOST_NATIVE_TESTS") == "1"


def test_native_artifacts_have_valid_frontmatter():
    gemini = read_text(".gemini/skills/zero-scout/SKILL.md")
    gemini_fm = yaml.safe_load(gemini.split("---", 2)[1])
    assert gemini_fm["name"] == "zero-scout"
    assert "skills/zero-scout/SKILL.md" in gemini

    opencode = read_text(".opencode/agents/zero-scout.md")
    agent_fm = yaml.safe_load(opencode.split("---", 2)[1])
    assert agent_fm["mode"] == "primary"
    assert "zs.rules.authorization" in opencode


@pytest.mark.skipif(not NATIVE, reason="opt-in: set ZS_HOST_NATIVE_TESTS=1 for host listing probes")
def test_opencode_lists_zero_scout_agent():
    if not shutil.which("opencode"):
        pytest.skip("opencode is not installed")
    result = subprocess.run(
        ["opencode", "agent", "list"], cwd=ROOT, capture_output=True, text=True, timeout=120
    )
    assert result.returncode == 0, result.stderr
    assert "zero-scout (primary)" in result.stdout


@pytest.mark.skipif(not NATIVE, reason="opt-in: set ZS_HOST_NATIVE_TESTS=1 for host listing probes")
def test_gemini_lists_zero_scout_skill():
    if not shutil.which("gemini"):
        pytest.skip("gemini is not installed")
    result = subprocess.run(
        ["gemini", "skills", "list", "--all"], cwd=ROOT, capture_output=True, text=True, timeout=120
    )
    assert result.returncode == 0, result.stderr
    assert "zero-scout [Enabled]" in result.stdout
