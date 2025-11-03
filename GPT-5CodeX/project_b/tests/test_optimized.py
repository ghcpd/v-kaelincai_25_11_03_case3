from __future__ import annotations

import importlib
import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

PROJECT_DIR = Path(__file__).resolve().parents[1]
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

import pytest

optimized_module = importlib.import_module("src.optimized_code")
analyze_latency = optimized_module.analyze_latency
LatencyValidationError = optimized_module.LatencyValidationError
LatencyComputationError = optimized_module.LatencyComputationError

DATA_PATH = PROJECT_DIR / "data" / "test_data.json"
LOG_PATH = PROJECT_DIR / "logs" / "log_optimized.txt"
JSON_METRICS_PATH = PROJECT_DIR / "logs" / "metrics_optimized.json"
PERF_PATH = PROJECT_DIR / "performance" / "time_optimized.txt"
PERF_JSON_PATH = PROJECT_DIR / "performance" / "performance_optimized.json"

TEST_CASES: List[Dict[str, Any]] = json.loads(DATA_PATH.read_text(encoding="utf-8"))
CASE_RESULTS: List[Dict[str, Any]] = []
SUCCESS_REPETITIONS = 400

_EXCEPTION_MAP = {
    "LatencyValidationError": LatencyValidationError,
    "LatencyComputationError": LatencyComputationError,
}


def _resolve_exception(name: str) -> type[Exception]:
    try:
        return _EXCEPTION_MAP[name]
    except KeyError as exc:  # pragma: no cover - defensive
        raise AssertionError(f"Unsupported expected error '{name}'.") from exc


def _assert_sequence(label: str, expected: List[float], observed: List[float]) -> None:
    assert len(expected) == len(observed), (
        f"Length mismatch for {label}: expected {len(expected)}, observed {len(observed)}"
    )
    for idx, (exp_value, obs_value) in enumerate(zip(expected, observed)):
        assert math.isclose(obs_value, exp_value, rel_tol=1e-6, abs_tol=1e-6), (
            f"Mismatch for {label}[{idx}]: expected {exp_value}, observed {obs_value}"
        )


def _assert_success(case: Dict[str, Any], output: Dict[str, Any]) -> None:
    expected = case["expected"]
    overall_expected = expected["overall"]
    overall_observed = output["overall"]

    assert overall_observed["count"] == overall_expected["count"], (
        f"Count mismatch for case {case['id']}: {overall_observed['count']}"
    )
    assert math.isclose(
        overall_observed["average"],
        overall_expected["average"],
        rel_tol=1e-6,
        abs_tol=1e-6,
    ), f"Average mismatch for case {case['id']}"
    assert math.isclose(
        overall_observed["median"],
        overall_expected["median"],
        rel_tol=1e-6,
        abs_tol=1e-6,
    ), f"Median mismatch for case {case['id']}"

    observed_percentiles = overall_observed["percentiles"]
    expected_percentiles = overall_expected["percentiles"]
    assert set(observed_percentiles) == set(expected_percentiles), (
        f"Percentile keys mismatch for case {case['id']}"
    )
    for key, exp_value in expected_percentiles.items():
        obs_value = observed_percentiles[key]
        assert math.isclose(obs_value, exp_value, rel_tol=1e-6, abs_tol=1e-6), (
            f"Percentile {key} mismatch for case {case['id']}: expected {exp_value}, observed {obs_value}"
        )

    rolling_expected = expected["rolling_window"]
    rolling_observed = output["rolling_window"]
    assert rolling_observed["window_size"] == rolling_expected["window_size"], (
        f"Window size mismatch for case {case['id']}"
    )
    _assert_sequence("rolling averages", rolling_expected["averages"], rolling_observed["averages"])
    _assert_sequence("rolling minimums", rolling_expected["minimums"], rolling_observed["minimums"])
    _assert_sequence("rolling maximums", rolling_expected["maximums"], rolling_observed["maximums"])

    metadata = output.get("metadata", {})
    assert metadata.get("analysis") == "latency_profile_optimized", (
        f"Unexpected analysis identifier for case {case['id']}: {metadata.get('analysis')}"
    )


@pytest.mark.parametrize("case", TEST_CASES, ids=lambda entry: entry["id"])
def test_analyze_latency(case: Dict[str, Any]) -> None:
    loops = SUCCESS_REPETITIONS if not case.get("expect_error") else 1
    start = time.perf_counter()
    success = False
    failure_reason: Optional[str] = None
    outcome: Optional[Dict[str, Any]] = None

    try:
        if case.get("expect_error"):
            analyze_latency(case["payload"])
            failure_reason = (
                f"Expected {case['expected_error']} but computation succeeded for case {case['id']}"
            )
            pytest.fail(failure_reason)
        else:
            for _ in range(loops):
                outcome = analyze_latency(case["payload"])
            _assert_success(case, outcome)
            success = True
    except Exception as exc:  # noqa: BLE001
        if case.get("expect_error"):
            expected_type = _resolve_exception(case["expected_error"])
            if isinstance(exc, expected_type):
                success = True
            else:
                failure_reason = (
                    f"Expected {expected_type.__name__} but observed {type(exc).__name__}: {exc}"
                )
                pytest.fail(failure_reason)
        else:
            failure_reason = f"Unexpected exception {type(exc).__name__}: {exc}"
            pytest.fail(failure_reason)
    finally:
        elapsed_ms = (time.perf_counter() - start) * 1000
        avg_per_call_ms = elapsed_ms / loops if loops else float("nan")
        CASE_RESULTS.append(
            {
                "id": case["id"],
                "category": case["category"],
                "success": success,
                "repetitions": loops,
                "total_duration_ms": elapsed_ms,
                "avg_per_call_ms": avg_per_call_ms,
                "details": outcome,
                "failure_reason": failure_reason,
            }
        )


def teardown_module(module: Any) -> None:  # noqa: ARG001
    if not CASE_RESULTS:
        return

    PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    PERF_PATH.parent.mkdir(parents=True, exist_ok=True)

    total_cases = len(CASE_RESULTS)
    successful_cases = sum(1 for result in CASE_RESULTS if result["success"])
    accuracy = successful_cases / total_cases

    category_totals: Dict[str, Dict[str, float]] = {}
    for result in CASE_RESULTS:
        bucket = category_totals.setdefault(result["category"], {"total": 0, "success": 0})
        bucket["total"] += 1
        if result["success"]:
            bucket["success"] += 1

    avg_total_duration = sum(item["total_duration_ms"] for item in CASE_RESULTS) / total_cases
    avg_per_call = sum(item["avg_per_call_ms"] for item in CASE_RESULTS) / total_cases

    log_lines = [
        "Test Execution Summary (Project B - Optimized)",
        "==============================================",
        f"Total cases: {total_cases}",
        f"Successful: {successful_cases}",
        f"Accuracy: {accuracy:.2%}",
        f"Average total duration per case (ms): {avg_total_duration:.3f}",
        f"Average per-call latency (ms): {avg_per_call:.6f}",
        "",
        "Per-category success rates:",
    ]

    for category, stats in sorted(category_totals.items()):
        success_rate = stats["success"] / stats["total"]
        log_lines.append(
            f"  - {category}: {stats['success']} / {stats['total']} ({success_rate:.2%})"
        )

    log_lines.append("")
    log_lines.append("Detailed case outcomes:")
    for result in CASE_RESULTS:
        status = "PASS" if result["success"] else "FAIL"
        line = (
            f"  * {result['id']}: {status} | total_ms={result['total_duration_ms']:.3f}"
            f" | per_call_ms={result['avg_per_call_ms']:.6f}"
        )
        if result["failure_reason"]:
            line += f" | reason={result['failure_reason']}"
        log_lines.append(line)

    LOG_PATH.write_text("\n".join(log_lines), encoding="utf-8")

    summary_payload: Dict[str, Any] = {
        "project": "project_b",
        "accuracy": accuracy,
        "total_cases": total_cases,
        "successful_cases": successful_cases,
        "average_total_duration_ms": avg_total_duration,
        "average_per_call_ms": avg_per_call,
        "cases": CASE_RESULTS,
        "category_breakdown": {
            key: {
                "total": value["total"],
                "success": value["success"],
                "success_rate": value["success"] / value["total"],
            }
            for key, value in category_totals.items()
        },
    }
    JSON_METRICS_PATH.write_text(json.dumps(summary_payload, indent=2), encoding="utf-8")

    performance_payload: Dict[str, Any] = {
        "project": "project_b",
        "total_runtime_ms": sum(item["total_duration_ms"] for item in CASE_RESULTS),
        "average_runtime_ms": avg_total_duration,
        "average_per_call_ms": avg_per_call,
        "max_per_call_ms": max(item["avg_per_call_ms"] for item in CASE_RESULTS),
        "min_per_call_ms": min(item["avg_per_call_ms"] for item in CASE_RESULTS),
    }
    serialized_performance = json.dumps(performance_payload, indent=2)
    PERF_PATH.write_text(serialized_performance, encoding="utf-8")
    PERF_JSON_PATH.write_text(serialized_performance, encoding="utf-8")
