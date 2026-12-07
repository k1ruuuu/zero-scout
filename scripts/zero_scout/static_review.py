"""Bounded local Python source review using a fixed Bandit invocation.

Only explicitly selected, owned Python files are copied to an isolated temporary
working directory for AST analysis. This is not a live-target scanner.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def review_python_files(root: Path, files: list[str], *, authorization_ref: str) -> dict:
    if not isinstance(authorization_ref, str) or not authorization_ref.strip():
        raise ValueError("operator must supply an authorization reference for local code")
    root = Path(root).resolve(strict=True)
    if not root.is_dir() or not 1 <= len(files) <= 20 or len(set(files)) != len(files):
        raise ValueError("select 1-20 distinct Python files under an existing local directory")
    with tempfile.TemporaryDirectory(prefix="zero-scout-review-") as tmp:
        isolated = Path(tmp)
        sources = {}
        for index, name in enumerate(files):
            rel = Path(name)
            if rel.is_absolute() or ".." in rel.parts or rel.suffix != ".py":
                raise ValueError("only relative Python paths inside the local root are accepted")
            source = root / rel
            if any(p.is_symlink() for p in [source, *source.parents] if p != root and p.is_relative_to(root)):
                raise ValueError("symlinked source paths are not accepted")
            resolved = source.resolve(strict=True)
            if not resolved.is_relative_to(root) or not resolved.is_file():
                raise ValueError("source must be a regular file inside the local root")
            with resolved.open("rb") as stream:
                content = stream.read(131073)
            if len(content) > 131072:
                raise ValueError("each local source must be at most 128 KiB")
            staged = f"source_{index:03d}.py"
            (isolated / staged).write_bytes(content)
            sources[staged] = {"path": rel.as_posix(), "sha256": hashlib.sha256(content).hexdigest()}
        command = [sys.executable, "-I", "-m", "bandit", "-q", "-f", "json", *sources]
        try:
            result = subprocess.run(command, cwd=isolated, stdin=subprocess.DEVNULL,
                                    capture_output=True, timeout=30, check=False, shell=False)
        except subprocess.TimeoutExpired as exc:
            raise ValueError("local review exceeded 30 seconds") from exc
        if result.returncode not in (0, 1) or len(result.stdout) > 8 * 1024 * 1024:
            raise ValueError("Bandit failed or exceeded output limit; check optional dependencies")
        try:
            raw = json.loads(result.stdout)
        except (ValueError, UnicodeError) as exc:
            raise ValueError("invalid Bandit response") from exc
        if not isinstance(raw, dict) or raw.get("errors") or not isinstance(raw.get("results"), list):
            raise ValueError("Bandit did not complete all requested file reviews")
        leads = []
        for issue in raw["results"]:
            staged = Path(issue.get("filename", "")).name
            rule = issue.get("test_id")
            line = issue.get("line_number")
            if staged not in sources or not isinstance(rule, str) or not re.fullmatch(r"B[0-9]{3}", rule):
                raise ValueError("unexpected Bandit issue metadata")
            if type(line) is not int or line < 1:
                raise ValueError("invalid Bandit line metadata")
            leads.append({"path": sources[staged]["path"], "source_sha256": sources[staged]["sha256"],
                          "line": line, "rule_id": rule, "status": "unreviewed",
                          "severity_hint": issue.get("issue_severity"),
                          "confidence_hint": issue.get("issue_confidence")})
        return {"tool": "bandit", "authorization_ref": authorization_ref,
                "files": list(sources.values()), "leads": leads,
                "confirmed_findings": 0, "requires_human_review": True}
