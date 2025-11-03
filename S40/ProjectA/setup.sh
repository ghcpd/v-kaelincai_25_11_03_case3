#!/bin/bash
set -euo pipefail

VENV_DIR=".venv_original"
PYTHON_BIN=${PYTHON_BIN:-python}

if [ ! -d "$VENV_DIR" ]; then
    "$PYTHON_BIN" -m venv "$VENV_DIR"
fi

if [ -f "$VENV_DIR/bin/activate" ]; then
    # POSIX shells
    # shellcheck disable=SC1090
    source "$VENV_DIR/bin/activate"
elif [ -f "$VENV_DIR/Scripts/activate" ]; then
    # Windows Git Bash / Cygwin
    # shellcheck disable=SC1091
    source "$VENV_DIR/Scripts/activate"
else
    echo "Unable to locate virtual environment activation script" >&2
    exit 1
fi

pip install --upgrade pip
pip install -r requirements.txt
