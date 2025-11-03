"""Performance instrumentation for Project A (baseline)."""
from __future__ import annotations

import json
import statistics
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List

from project_a.src.original_code import LatencyAnalyzer

ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = ROOT / "test_data.json"
LOG_DIR = ROOT / "project_a" / "logs"
PERF_DIR = ROOT / "project_a" / "performance"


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
        records = []
        cycle_len = len(cycle)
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


def run(iterations: int = 5) -> Dict[str, Any]:
    ensure_dirs()
    cases = load_cases()
    analyzer = LatencyAnalyzer()

    summary: List[Dict[str, Any]] = []
    log_lines: List[str] = []

    for case in cases:
        requests = build_requests(case["data"])
        k = case["k"]

        durations: List[float] = []
        operations: List[int] = []
        payloads: List[Any] = []

        # Warmup to avoid first-run anomalies
        analyzer.top_k_slowest_endpoints(requests, k)

        for _ in range(iterations):
            start = time.perf_counter()
            result = analyzer.top_k_slowest_endpoints(requests, k)
            durations.append((time.perf_counter() - start) * 1000)
            operations.append(result["operations"])
            payloads.append(result)

        case_summary = {
            "case": case["name"],
            "records": len(requests),
            "k": k,
            "mean_runtime_ms": statistics.mean(durations),
            "stdev_runtime_ms": statistics.pstdev(durations) if len(durations) > 1 else 0.0,
            "last_reported_runtime_ms": payloads[-1]["runtime_ms"],
            "operations": payloads[-1]["operations"],
            "operations_per_record": payloads[-1]["operations"] / max(len(requests), 1),
            "expected_operation_ceiling": case["expected"]["operation_ceiling"],
        }
        summary.append(case_summary)
        log_lines.append(
            f"[BASELINE] {case['name']}: mean={case_summary['mean_runtime_ms']:.3f}ms, "
            f"ops={case_summary['operations']}"
        )

    metrics = {
        "iterations": iterations,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "cases": summary,
    }

    with (LOG_DIR / "log_original.txt").open("w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines) + "\n")

    with (PERF_DIR / "metrics_original.json").open("w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2)

    return metrics


if __name__ == "__main__":
    run()
