"""Unit checks of the standalone internal bootstrap; real wheel tests run in CI."""
import importlib.util
from hashlib import sha256
from pathlib import Path

import pytest

from zero_scout.manifest import ROOT

spec = importlib.util.spec_from_file_location("review_runtime", ROOT / "scripts/review_runtime.py")
rt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rt)


def test_invalid_wheel_name_fails_before_workspace(tmp_path):
    wheel = tmp_path / "other-6.0-py3-none-any.whl"
    wheel.write_bytes(b"x")
    dest = tmp_path / "runtime"
    with pytest.raises(ValueError):
        rt.provision(dest, wheel, sha256(b"x").hexdigest(), "none")
    assert not dest.exists()


def test_digest_mismatch_fails_before_workspace(tmp_path):
    wheel = tmp_path / "PyYAML-6.0.2-py3-none-any.whl"
    wheel.write_bytes(b"x")
    dest = tmp_path / "runtime"
    with pytest.raises(ValueError):
        rt.provision(dest, wheel, "0"*64, "none")
    assert not dest.exists()


def test_stale_pointer_and_lock(tmp_path):
    root = rt._root(tmp_path / "runtime")
    assert rt._active(root) is None
    with rt._locked(root):
        with pytest.raises(ValueError, match="busy"):
            with rt._locked(root):
                pass
    rt._write(root / "active.json", {"runtime_id": "a"*32})
    with pytest.raises(ValueError, match="stale"):
        rt._require_current(root, "none")


def test_invalid_runtime_path_rejected(tmp_path):
    root = rt._root(tmp_path / "runtime")
    with pytest.raises(ValueError):
        rt._runtime_path(root, "../outside")


def test_workspace_in_repository_rejected():
    with pytest.raises(ValueError, match="outside repository"):
        rt._root(ROOT)

def test_existing_unrelated_directory_is_not_adopted(tmp_path):
    root = tmp_path / "unrelated"
    root.mkdir()
    existing = root / "active.json"
    existing.write_text('{"unrelated":true}')
    with pytest.raises(ValueError, match="dedicated empty"):
        rt._root(root)
    assert existing.read_text() == '{"unrelated":true}'


def test_nested_repository_workspace_rejected_before_creation():
    path = ROOT / "not-created-by-test"
    assert not path.exists()
    with pytest.raises(ValueError, match="outside repository"):
        rt._root(path)
    assert not path.exists()
