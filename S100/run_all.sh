#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"

run_project() {
  local project_dir="$1"
  local setup_script="$2"
  local test_script="$3"
  cd "$ROOT_DIR/$project_dir"

  if [[ -f "$setup_script" ]]; then
    echo "[run_all] Setting up $project_dir"
    bash "$setup_script"
  fi

  echo "[run_all] Executing tests for $project_dir"
  bash "$test_script"
  cd "$ROOT_DIR"
}

run_project "project_a" "setup.sh" "run_tests.sh"
run_project "project_b" "setup_optimized.sh" "run_tests.sh"

echo "[run_all] Generating comparison artefacts"
python "$ROOT_DIR/scripts/generate_comparison.py"

echo "[run_all] Complete"
