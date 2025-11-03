#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$ROOT_DIR/.venv"

if [[ -d "$VENV_DIR" ]]; then
  source "$VENV_DIR/bin/activate"
fi

export PYTHONPATH="$ROOT_DIR/src:${PYTHONPATH:-}"

cd "$ROOT_DIR"

pytest tests/test_optimized.py --maxfail=1 --disable-warnings -q
python tests/performance_suite.py > "$ROOT_DIR/logs/performance_stdout.txt"

python - <<'PY'
from pathlib import Path
import json
root = Path(__file__).resolve().parent
metrics_file = root / "performance" / "metrics_optimized.json"
if metrics_file.exists():
    with metrics_file.open("r", encoding="utf-8") as fh:
        metrics = json.load(fh)
    header = "| Case | Mean Runtime (ms) | Operations | Speedup vs Baseline |\n|---|---|---|---|"
    rows = []
    for case in metrics["cases"]:
        speedup = case.get("speedup_vs_baseline")
        speedup_txt = f"{speedup:.2f}x" if speedup else "n/a"
        rows.append(
            f"| {case['case']} | {case['mean_runtime_ms']:.3f} | {case['operations']} | {speedup_txt} |"
        )
    print(header)
    print("\n".join(rows))
else:
    print("No performance metrics available.")
PY
