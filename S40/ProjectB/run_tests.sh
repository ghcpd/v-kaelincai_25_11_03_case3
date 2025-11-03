#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

./setup_optimized.sh >/dev/null 2>&1 || ./setup_optimized.sh

if [ -f ".venv_optimized/bin/python" ]; then
    PY_EXEC=".venv_optimized/bin/python"
elif [ -f ".venv_optimized/Scripts/python.exe" ]; then
    PY_EXEC=".venv_optimized/Scripts/python.exe"
else
    PY_EXEC="${PYTHON_BIN:-python}"
fi

"$PY_EXEC" -m pytest tests --maxfail=1 -q "$@"
