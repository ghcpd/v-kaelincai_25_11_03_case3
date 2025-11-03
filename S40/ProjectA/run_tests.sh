#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

./setup.sh >/dev/null 2>&1 || ./setup.sh

if [ -f ".venv_original/bin/python" ]; then
    PY_EXEC=".venv_original/bin/python"
elif [ -f ".venv_original/Scripts/python.exe" ]; then
    PY_EXEC=".venv_original/Scripts/python.exe"
else
    PY_EXEC="${PYTHON_BIN:-python}"
fi

"$PY_EXEC" -m pytest tests --maxfail=1 -q "$@"
