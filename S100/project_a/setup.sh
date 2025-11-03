#!/usr/bin/env bash
set -euo pipefail

VENV_DIR=".venv"

python -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"

pip install --upgrade pip
pip install -r requirements.txt

echo "Project A environment ready. Activate with: source $VENV_DIR/bin/activate"
