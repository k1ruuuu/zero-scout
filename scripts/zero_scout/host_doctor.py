from __future__ import annotations

import shutil
from .manifest import ROOT

HOSTS = {
    "codex": ".agents/skills/zero-scout/SKILL.md",
    "claude": ".claude/skills/zero-scout/SKILL.md",
    "opencode": ".opencode/skills/zero-scout/SKILL.md",
    "gemini": ".gemini/skills/zero-scout/SKILL.md",
}


def inspect_hosts() -> dict:
    """Inspect local presence only; never launch agents or infer runtime behavior."""
    hosts = []
    for binary, relative in HOSTS.items():
        path = ROOT / relative
        installed = shutil.which(binary) is not None
        present = path.is_file()
        hosts.append({"host": binary, "cli_on_path": installed, "skill_path": relative,
                      "skill_present": present, "runtime_verified": False,
                      "status": "manual_smoke_required" if installed and present else "blocked"})
    return {"hosts": hosts, "runtime_verified": False,
            "note": "CLI and file presence are not proof of discovery or behavior."}
