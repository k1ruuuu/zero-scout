"""Integration test using two real, separately obtained PyYAML wheels in CI."""
from hashlib import sha256
from pathlib import Path
import sys
import tempfile

import review_runtime as runtime


def exercise(first: Path, second: Path):
    with tempfile.TemporaryDirectory(prefix="zs-runtime-test-") as directory:
        workspace = Path(directory) / "managed"
        a = runtime.provision(workspace, first, sha256(first.read_bytes()).hexdigest(), "none")
        assert runtime.status(workspace)["runtime_id"] == a["runtime_id"]
        b = runtime.provision(workspace, second, sha256(second.read_bytes()).hexdigest(), a["runtime_id"])
        assert a["version"] != b["version"]
        assert runtime.status(workspace)["runtime_id"] == b["runtime_id"]
        try:
            runtime.rollback(workspace, a["runtime_id"], a["runtime_id"])
        except ValueError:
            pass
        else:
            raise AssertionError("stale activation was accepted")
        # A corrupt wheel with a matching declared digest must fail staging and
        # leave the existing environment active.
        broken = Path(directory) / first.name
        broken.write_bytes(b"not a wheel")
        try:
            runtime.provision(workspace, broken, sha256(broken.read_bytes()).hexdigest(), b["runtime_id"])
        except ValueError:
            pass
        else:
            raise AssertionError("corrupt wheel was accepted")
        assert runtime.status(workspace)["runtime_id"] == b["runtime_id"]
        back = runtime.rollback(workspace, a["runtime_id"], b["runtime_id"])
        assert runtime.status(workspace)["version"] == a["version"]
        assert back["runtime_id"] == a["runtime_id"]
        print("PASS: real local-wheel provision, update, stale revision rejection, failed-stage recovery, rollback")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("expected two PyYAML wheel paths")
    exercise(Path(sys.argv[1]), Path(sys.argv[2]))
