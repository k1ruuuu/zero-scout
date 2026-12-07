#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PYTHONPATH="scripts${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONPATH

python3 -m zero_scout validate

if python3 -c "import pytest" >/dev/null 2>&1; then
    python3 -m pytest -q
else
    echo "pytest not installed; skipping tests" >&2
fi
