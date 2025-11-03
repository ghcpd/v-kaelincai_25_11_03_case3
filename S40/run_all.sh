#!/bin/bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

printf '\n== Running Project A (baseline) ==\n'
(cd "$ROOT_DIR/ProjectA" && bash ./run_tests.sh)

printf '\n== Running Project B (optimized) ==\n'
(cd "$ROOT_DIR/ProjectB" && bash ./run_tests.sh)

python - <<'PYCODE'
import json
import pathlib

root = pathlib.Path(__file__).resolve().parent
baseline_perf_path = root / "ProjectA" / "performance" / "time_original.txt"
optimized_perf_path = root / "ProjectB" / "performance" / "time_optimized.txt"
report_path = root / "compare_report.md"

baseline_perf = json.loads(baseline_perf_path.read_text(encoding="utf-8"))
optimized_perf = json.loads(optimized_perf_path.read_text(encoding="utf-8"))

project_a_duration = baseline_perf.get("duration_seconds")
baseline_duration_b = optimized_perf.get("baseline_duration")
project_b_duration = optimized_perf.get("optimized_duration")
min_speedup_expected = optimized_perf.get("expected_min_speedup")
speedup = optimized_perf.get("speedup")

if project_a_duration is None:
    project_a_duration = baseline_duration_b

if speedup is None and project_a_duration and project_b_duration:
    speedup = project_a_duration / project_b_duration if project_b_duration else float("inf")

if project_b_duration:
    improvement_delta = speedup - min_speedup_expected if speedup is not None and min_speedup_expected is not None else None
else:
    improvement_delta = None

report_text = report_path.read_text(encoding="utf-8")
replacements = [
    ("_pending_", f"{float(project_a_duration):.6f} s" if project_a_duration is not None else "n/a"),
    ("_pending_", f"{float(project_b_duration):.6f} s" if project_b_duration is not None else "n/a"),
    ("_pending_", f"{float(speedup):.2f}×" if speedup is not None else "n/a"),
    ("TBD", f"{float(speedup):.2f}×" if speedup is not None else "n/a"),
    ("TBD", f"+{improvement_delta:.2f}× vs. min" if improvement_delta is not None else "n/a"),
]
for placeholder, value in replacements:
    if placeholder in report_text:
        report_text = report_text.replace(placeholder, value, 1)

report_path.write_text(report_text, encoding="utf-8")

print("\nUpdated compare_report.md with latest performance metrics.")
print(f"Project A duration: {project_a_duration:.6f}s" if project_a_duration is not None else "No Project A duration available.")
print(f"Project B duration: {project_b_duration:.6f}s" if project_b_duration is not None else "No Project B duration available.")
print(f"Speedup: {speedup:.2f}x" if speedup is not None else "No speedup calculated.")
PYCODE
