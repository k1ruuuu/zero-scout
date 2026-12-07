import os
import subprocess
import sys

import yaml

from zero_scout.manifest import ROOT, registry_entries


def registered_ids(data):
    return {item["id"] for _, item in registry_entries(data)}


def copy_data(sample):
    return yaml.safe_load(yaml.safe_dump(sample))


def run_cli(*arguments):
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(ROOT / "scripts")
    return subprocess.run(
        [sys.executable, "-m", "zero_scout", *arguments],
        cwd=ROOT,
        env=environment,
        capture_output=True,
        text=True,
    )
