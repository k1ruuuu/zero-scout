#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PYTHONPATH="scripts${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONPATH

python3 -m zero_scout validate
python3 scripts/update_readme_metrics.py --check

if ! python3 -c "import pytest" >/dev/null 2>&1; then
    echo "pytest is required for checks.sh: install it with python3 -m pip install pytest" >&2
    exit 1
fi
python3 -m pytest -q
