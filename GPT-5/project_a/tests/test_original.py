import json
import os
import time
from pathlib import Path
import statistics
import sys

# Ensure repository root is on sys.path so that 'project_a' package resolves when running inside its folder.
ROOT_FOR_PATH = Path(__file__).resolve().parents[2]
if str(ROOT_FOR_PATH) not in sys.path:
    sys.path.insert(0, str(ROOT_FOR_PATH))

from project_a.src.original_code import process_tasks, measure_performance  # type: ignore

ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = ROOT / "test_data.json"
LOG_DIR = ROOT / "project_a" / "logs"
PERF_DIR = ROOT / "project_a" / "performance"
LOG_DIR.mkdir(exist_ok=True)
PERF_DIR.mkdir(exist_ok=True)


def load_tasks():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    raw_tasks = data["tasks"]
    tasks = []
    for t in raw_tasks:
        # Only include tasks with numbers for processing; keep others as error tests
        tasks.append({"id": t.get("id"), "numbers": t.get("numbers")})
    return raw_tasks, tasks


def expected_lookup(raw_tasks):
    exp = {}
    for t in raw_tasks:
        if "expected" in t:
            exp[t["id"]] = t["expected"]
        elif "expected_error" in t:
            exp[t["id"]] = {"error": t["expected_error"]}
    return exp


def run_tests():
    raw_tasks, tasks = load_tasks()
    expectations = expected_lookup(raw_tasks)
    perf = measure_performance(tasks)
    results = perf["results"]

    success = 0
    total = len(results)
    latencies = []
    mismatches = []

    for r in results:
        tid = r["id"]
        exp = expectations.get(tid)
        if exp is None:
            mismatches.append((tid, "No expectation found"))
            continue
        if r.get("error") is None:
            # Validate numeric outputs
            if (
                r.get("sum_squares") == exp.get("sum_squares")
                and r.get("top3") == exp.get("top3")
                and r.get("prime_count") == exp.get("prime_count")
            ):
                success += 1
            else:
                mismatches.append((tid, f"Value mismatch: got={r}, expected={exp}"))
            lat = r.get("_latency_seconds")
            if isinstance(lat, (int, float)):
                latencies.append(lat)
        else:
            # Error case
            expected_error = exp.get("error")
            if expected_error and expected_error in r.get("error", ""):
                success += 1
            else:
                mismatches.append((tid, f"Error mismatch: got={r.get('error')}, expected={expected_error}"))

    avg_latency = statistics.mean(latencies) if latencies else 0.0
    max_latency = max(latencies) if latencies else 0.0

    summary = {
        "total_tasks": total,
        "successful": success,
        "failed": total - success,
        "avg_latency_seconds": round(avg_latency, 6),
        "max_latency_seconds": round(max_latency, 6),
        "throughput_tasks_per_sec": perf["throughput_tasks_per_sec"],
        "total_time_seconds": perf["total_time_seconds"],
        "mismatches": mismatches,
    }

    with open(LOG_DIR / "log_original.txt", "w", encoding="utf-8") as lf:
        lf.write(json.dumps({"results": results, "summary": summary}, indent=2))
    with open(PERF_DIR / "time_original.txt", "w", encoding="utf-8") as pf:
        pf.write(json.dumps(summary, indent=2))

    print("PROJECT A TEST SUMMARY")
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    run_tests()
