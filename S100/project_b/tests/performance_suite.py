"""Performance instrumentation for the optimised implementation (Project B)."""
from __future__ import annotations

import json
import statistics
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List

from project_b.src.optimized_code import OptimizedLatencyAnalyzer

ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = ROOT / "test_data.json"
LOG_DIR = ROOT / "project_b" / "logs"
PERF_DIR = ROOT / "project_b" / "performance"
BASELINE_METRICS = ROOT / "project_a" / "performance" / "metrics_original.json"


def load_cases() -> List[Dict[str, Any]]:
    with DATA_FILE.open("r", encoding="utf-8") as fh:
        payload = json.load(fh)
    return [case for case in payload["cases"] if "error" not in case["expected"]]


def build_requests(spec: Dict[str, Any]) -> Iterable[Dict[str, Any]]:
    if spec["type"] == "explicit":
        return list(spec["records"])
    if spec["type"] == "synthetic_uniform":
        num = spec["num_endpoints"]
        per_endpoint = spec["requests_per_endpoint"]
        base = spec["base_latency"]
        cycle = spec["noise_cycle"]
        cycle_len = len(cycle)
        records = []
        for idx in range(num):
            for order in range(per_endpoint):
                latency = base + idx + cycle[order % cycle_len]
                records.append({
                    "endpoint": f"endpoint_{idx}",
                    "latency_ms": latency,
                })
        return records
    raise ValueError(f"Unsupported data generation type: {spec['type']}")


def ensure_dirs() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    PERF_DIR.mkdir(parents=True, exist_ok=True)


def load_baseline_lookup() -> Dict[str, float]:
    if not BASELINE_METRICS.exists():
        return {}
    with BASELINE_METRICS.open("r", encoding="utf-8") as fh:
        payload = json.load(fh)
    return {case["case"]: case["mean_runtime_ms"] for case in payload.get("cases", [])}


def run(iterations: int = 5) -> Dict[str, Any]:
    ensure_dirs()
    cases = load_cases()
    analyzer = OptimizedLatencyAnalyzer()
    baseline_lookup = load_baseline_lookup()

    summary: List[Dict[str, Any]] = []
    log_lines: List[str] = []

    for case in cases:
        requests = build_requests(case["data"])
        k = case["k"]

        durations: List[float] = []
        operations: List[int] = []

        analyzer.top_k_slowest_endpoints(requests, k)  # warmup

        for _ in range(iterations):
            start = time.perf_counter()
            result = analyzer.top_k_slowest_endpoints(requests, k)
            durations.append((time.perf_counter() - start) * 1000)
            operations.append(result["operations"])

        mean_runtime = statistics.mean(durations)
        baseline_mean = baseline_lookup.get(case["name"])
        speedup = None
        if baseline_mean and baseline_mean > 0:
            speedup = baseline_mean / mean_runtime

        case_summary = {
            "case": case["name"],
            "records": len(requests),
            "k": k,
            "mean_runtime_ms": mean_runtime,
            "stdev_runtime_ms": statistics.pstdev(durations) if len(durations) > 1 else 0.0,
            "operations": operations[-1],
            "expected_operation_ceiling": case["expected"]["optimized_operation_ceiling"],
            "baseline_mean_runtime_ms": baseline_mean,
            "speedup_vs_baseline": speedup,
        }
        summary.append(case_summary)
        speedup_txt = f", speedup={speedup:.2f}x" if speedup else ""
        log_lines.append(
            f"[OPTIMISED] {case['name']}: mean={mean_runtime:.3f}ms, ops={operations[-1]}{speedup_txt}"
        )

    metrics = {
        "iterations": iterations,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "cases": summary,
    }

    with (LOG_DIR / "log_optimized.txt").open("w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")

    with (PERF_DIR / "metrics_optimized.json").open("w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2)

    return metrics


if __name__ == "__main__":
    run()
