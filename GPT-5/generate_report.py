"""Generate comparison report between Project A and Project B performance results.
Reads performance summaries and produces compare_report.md.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
A_FILE = ROOT / "project_a" / "performance" / "time_original.txt"
B_FILE = ROOT / "project_b" / "performance" / "time_optimized.txt"
OUT_FILE = ROOT / "compare_report.md"


def load(path: Path):
    if not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def compute_improvement(a, b):
    if not a or not b:
        return {}
    t_a = a.get("total_time_seconds", 0)
    t_b = b.get("total_time_seconds", 0)
    thr_a = a.get("throughput_tasks_per_sec", 0)
    thr_b = b.get("throughput_tasks_per_sec", 0)
    latency_a = a.get("avg_latency_seconds", 0)
    latency_b = b.get("avg_latency_seconds", 0)
    speedup_time = (t_a / t_b) if t_b else None
    speedup_throughput = (thr_b / thr_a) if thr_a else None
    latency_reduction = (latency_a - latency_b) if latency_a and latency_b else None
    return {
        "speedup_total_time": round(speedup_time, 3) if speedup_time else None,
        "speedup_throughput": round(speedup_throughput, 3) if speedup_throughput else None,
        "avg_latency_reduction_seconds": round(latency_reduction, 6) if latency_reduction else None,
    }


def main():
    a = load(A_FILE)
    b = load(B_FILE)
    improvement = compute_improvement(a, b)
    lines = [
        "# Performance Comparison Report",
        "",
        "## Summary",
        f"Project A total time: {a.get('total_time_seconds') if a else 'N/A'} seconds",
        f"Project B total time: {b.get('total_time_seconds') if b else 'N/A'} seconds",
        f"Project A throughput: {a.get('throughput_tasks_per_sec') if a else 'N/A'} tasks/sec",
        f"Project B throughput: {b.get('throughput_tasks_per_sec') if b else 'N/A'} tasks/sec",
        "",
        "## Improvements",
        json.dumps(improvement, indent=2),
        "",
        "## Detailed Results",
        "### Project A Summary",
        json.dumps(a, indent=2) if a else "(missing)",
        "### Project B Summary",
        json.dumps(b, indent=2) if b else "(missing)",
        "",
        "## Notes",
        "Optimizations include algorithmic improvements, caching, vectorization, and selective parallelism.",
        "Performance numbers are approximate and depend on the execution environment.",
    ]
    OUT_FILE.write_text("\n".join(lines), encoding="utf-8")
    print("Generated compare_report.md")


if __name__ == "__main__":
    main()
