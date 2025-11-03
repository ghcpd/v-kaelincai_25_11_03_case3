#!/usr/bin/env bash
set -euo pipefail

# Master script: run both projects and generate comparison report.

pushd project_a >/dev/null
bash setup.sh
bash run_tests.sh
popd >/dev/null

pushd project_b >/dev/null
bash setup_optimized.sh
bash run_tests.sh
popd >/dev/null

python generate_report.py

echo "All tests executed. See compare_report.md for summary."