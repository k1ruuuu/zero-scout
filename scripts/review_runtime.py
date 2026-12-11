#!/usr/bin/env python3
"""Explicit lifecycle of Zero-Scout's own PyYAML runtime, using a reviewed local wheel.

This standalone bootstrap works before PyYAML is installed. It is not a catalog
installer, generic command runner, or security-tool adapter. It only installs the
existing internal dependency PyYAML into a new isolated venv. Never use an untrusted
wheel. Hash matching is not publisher authentication. The workspace must be owned
by the operator and trusted against concurrent external edits.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from hashlib import sha256
import json
import os
import platform
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
import venv

ROOT = Path(__file__).resolve().parents[1]
DIGEST = re.compile(r"[a-f0-9]{64}")
ID = re.compile(r"[a-f0-9]{32}")
WHEEL = re.compile(r"(?i:pyyaml)-(6\.[0-9]+(?:\.[0-9]+)?)(?:-[0-9][A-Za-z0-9]*)?-[A-Za-z0-9_.]+-[A-Za-z0-9_.]+-[A-Za-z0-9_.]+\.whl")
MAX_WHEEL = 20 * 1024 * 1024


def _json(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("invalid lifecycle record")
    with path.open("rb") as handle:
        raw = handle.read(16385)
    if len(raw) > 16384:
        raise ValueError("oversized lifecycle record")
    return json.loads(raw.decode("utf-8"))


def _write(path, data):
    if path.is_symlink():
        raise ValueError("symlink record refused")
    fd, name = tempfile.mkstemp(prefix=".record-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, sort_keys=True)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def _root(path):
    if path.is_symlink():
        raise ValueError("symlink workspace refused")
    root = path.resolve()
    if root == ROOT or root in ROOT.parents or root.is_relative_to(ROOT):
        raise ValueError("runtime workspace must be outside repository")
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    if os.name != "nt" and root.stat().st_mode & 0o022:
        raise ValueError("runtime workspace must not be group/world writable")
    marker = root / ".zero-scout-runtime"
    if not marker.exists() and not marker.is_symlink():
        if any(root.iterdir()):
            raise ValueError("use a dedicated empty runtime workspace")
        # Do not silently adopt an unrelated directory or pointer.
        with marker.open("x", encoding="ascii") as handle:
            handle.write("zero-scout-runtime-v1\n")
    if marker.is_symlink() or not marker.is_file():
        raise ValueError("invalid runtime workspace marker")
    with marker.open("rb") as handle:
        if handle.read(128) != b"zero-scout-runtime-v1\n":
            raise ValueError("unsupported runtime workspace marker")
    return root


@contextmanager
def _locked(root):
    lock = root / ".lifecycle-lock"
    try:
        lock.mkdir(mode=0o700)
    except FileExistsError as exc:
        raise ValueError("workspace busy; inspect stale lock manually") from exc
    try:
        yield
    finally:
        lock.rmdir()


def _active(root):
    path = root / "active.json"
    if not path.exists() and not path.is_symlink():
        return None
    record = _json(path)
    if not isinstance(record, dict) or set(record) != {"runtime_id"} or not isinstance(record["runtime_id"], str) or not ID.fullmatch(record["runtime_id"]):
        raise ValueError("invalid active runtime pointer")
    return record["runtime_id"]


def _runtime_path(root, identifier):
    if not isinstance(identifier, str) or not ID.fullmatch(identifier):
        raise ValueError("invalid runtime identifier")
    path = root / identifier
    if path.is_symlink() or not path.is_dir():
        raise ValueError("runtime directory not found")
    return path


def _python(runtime):
    return runtime / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def _call(runtime, args):
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith(("PIP_", "PYTHON", "VIRTUAL_ENV"))}
    env["PIP_CONFIG_FILE"] = os.devnull
    env["PIP_DISABLE_PIP_VERSION_CHECK"] = "1"
    completed = subprocess.run([str(_python(runtime)), "-I", *args], env=env,
                               cwd=runtime, check=False, capture_output=True,
                               text=True, timeout=180)
    if completed.returncode:
        raise ValueError("managed runtime command failed (check reviewed wheel and Python compatibility)")
    return completed.stdout.strip()


def _health(runtime, version):
    actual = _call(runtime, ["-c", "import yaml; assert yaml.safe_load('a: 1') == {'a': 1}; print(yaml.__version__)"])
    if actual != version:
        raise ValueError("installed PyYAML release differs from expected version")
    _call(runtime, ["-m", "pip", "--isolated", "check"])


def _metadata(runtime, identifier):
    record = _json(runtime / "release.json")
    if (not isinstance(record, dict) or set(record) != {"runtime_id", "version", "wheel_sha256", "python", "platform", "architecture"}
            or record["runtime_id"] != identifier or not isinstance(record["version"], str)
            or not re.fullmatch(r"6\.[0-9]+(?:\.[0-9]+)?", record["version"])
            or not isinstance(record["wheel_sha256"], str) or not DIGEST.fullmatch(record["wheel_sha256"])
            or record["python"] != ".".join(map(str, sys.version_info[:3]))
            or record["platform"] != platform.system() or record["architecture"] != platform.machine()):
        raise ValueError("invalid or incompatible managed runtime metadata")
    return record


def _require_current(root, expected):
    current = _active(root)
    if expected == "none":
        expected = None
    if current != expected:
        raise ValueError("stale active runtime; inspect status and approve current identifier")
    return current


def provision(workspace, wheel, expected_digest, expected_active):
    if sys.version_info < (3, 12):
        raise ValueError("Python 3.12+ required")
    if not isinstance(expected_digest, str) or not DIGEST.fullmatch(expected_digest):
        raise ValueError("approved SHA-256 required")
    match = WHEEL.fullmatch(wheel.name)
    if not match or wheel.is_symlink() or not wheel.is_file():
        raise ValueError("only a local PyYAML 6.x wheel is accepted")
    version = match.group(1)
    with wheel.open("rb") as handle:
        content = handle.read(MAX_WHEEL + 1)
    if len(content) > MAX_WHEEL or sha256(content).hexdigest() != expected_digest:
        raise ValueError("wheel size or digest mismatch")
    root = _root(workspace)
    with _locked(root):
        old = _require_current(root, expected_active)
        identifier = uuid.uuid4().hex
        runtime = root / identifier
        runtime.mkdir(mode=0o700)
        try:
            venv.EnvBuilder(with_pip=True, system_site_packages=False).create(runtime)
            # Pip receives only this reviewed, copied wheel. No indexes, dependency
            # discovery, arbitrary package names, editable or source installations.
            copy = runtime / wheel.name
            copy.write_bytes(content)
            requirements = runtime / "reviewed-requirement.txt"
            requirements.write_text(f"PyYAML @ {copy.as_uri()} --hash=sha256:{expected_digest}\n", encoding="utf-8")
            _call(runtime, ["-m", "pip", "--isolated", "install", "--no-index", "--no-deps",
                            "--only-binary=:all:", "--require-hashes", "--no-cache-dir",
                            "--disable-pip-version-check", "-r", str(requirements)])
            _health(runtime, version)
            record = {"runtime_id": identifier, "version": version,
                      "wheel_sha256": expected_digest, "python": ".".join(map(str, sys.version_info[:3])),
                      "platform": platform.system(), "architecture": platform.machine()}
            _write(runtime / "release.json", record)
            copy.unlink()
            requirements.unlink()
            _write(root / "active.json", {"runtime_id": identifier})
        except BaseException:
            # Activation is last. A failed stage never replaces the old pointer.
            shutil.rmtree(runtime)
            raise
        return {**record, "previous_runtime_id": old, "python_path": str(_python(runtime)),
                "status": "internal-runtime-activated"}


def rollback(workspace, identifier, expected_active):
    root = _root(workspace)
    with _locked(root):
        old = _require_current(root, expected_active)
        runtime = _runtime_path(root, identifier)
        record = _metadata(runtime, identifier)
        _health(runtime, record["version"])
        _write(root / "active.json", {"runtime_id": identifier})
        return {**record, "previous_runtime_id": old, "python_path": str(_python(runtime)),
                "status": "internal-runtime-reactivated"}


def status(workspace):
    root = _root(workspace)
    with _locked(root):
        current = _active(root)
        if current is None:
            return {"status": "no-active-runtime", "runtime_id": None}
        runtime = _runtime_path(root, current)
        record = _metadata(runtime, current)
        _health(runtime, record["version"])
        return {**record, "python_path": str(_python(runtime)), "status": "internal-runtime-health-checked"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True, type=Path)
    sub = parser.add_subparsers(dest="command", required=True)
    install = sub.add_parser("provision", help="stage reviewed PyYAML wheel and activate isolated runtime")
    install.add_argument("--wheel", required=True, type=Path)
    install.add_argument("--approved-sha256", required=True)
    install.add_argument("--expected-active", required=True)
    back = sub.add_parser("rollback", help="reactivate a previously managed runtime")
    back.add_argument("--runtime-id", required=True)
    back.add_argument("--expected-active", required=True)
    sub.add_parser("status")
    args = parser.parse_args(argv)
    try:
        if args.command == "provision":
            result = provision(args.workspace, args.wheel, args.approved_sha256, args.expected_active)
        elif args.command == "rollback":
            result = rollback(args.workspace, args.runtime_id, args.expected_active)
        else:
            result = status(args.workspace)
        print(json.dumps(result, sort_keys=True))
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
