import importlib.util
import sys
import json
import time
from pathlib import Path

import pytest

from src.optimized_code import LatencyAnalyzerFast

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "test_data.json"
LOG_PATH = BASE_DIR / "logs" / "log_optimized.txt"
PERF_PATH = BASE_DIR / "performance" / "time_optimized.txt"
PROJECT_ROOT = BASE_DIR.parent


def _load_cases() -> dict:
    with DATA_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _expanded_payload(payload: dict) -> dict:
    repeat = int(payload.get("repeat", 1))
    latencies = payload.get("latencies", [])
    expanded = list(latencies) * repeat if repeat > 1 else list(latencies)
    updated = dict(payload)
    updated["latencies"] = expanded
    updated.pop("repeat", None)
    return updated


def _baseline_analyzer():
    module_path = PROJECT_ROOT / "ProjectA" / "src" / "original_code.py"
    spec = importlib.util.spec_from_file_location("baseline_original", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)  # type: ignore[assignment]
    return module.LatencyAnalyzer()


def _ensure_paths():
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    PERF_PATH.parent.mkdir(parents=True, exist_ok=True)


TEST_DATA = _load_cases()
NON_INVALID_CASES = [case for case in TEST_DATA["cases"] if case["type"] != "invalid"]


@pytest.mark.parametrize("case", NON_INVALID_CASES, ids=lambda case: case["id"])
def test_expected_outputs(case):
    analyzer = LatencyAnalyzerFast()
    payload = _expanded_payload(case["payload"])
    expected = case["expected"]

    summary = analyzer.analyze(payload)

    assert summary.average == pytest.approx(expected["average"], rel=1e-6)
    assert summary.maximum == pytest.approx(expected["maximum"], rel=1e-6)
    assert summary.minimum == pytest.approx(expected["minimum"], rel=1e-6)

    for key, value in expected["percentiles"].items():
        assert summary.percentiles[key] == pytest.approx(value, rel=1e-6)

    if "moving_average" in expected:
        assert summary.moving_average == pytest.approx(expected["moving_average"], rel=1e-6)
    else:
        head = expected.get("moving_average_first")
        tail = expected.get("moving_average_last")
        if head:
            assert summary.moving_average[: len(head)] == pytest.approx(head, rel=1e-6)
        if tail:
            assert summary.moving_average[-len(tail) :] == pytest.approx(tail, rel=1e-6)

    assert summary.threshold_exceed_count == expected["threshold_exceed_count"]
    assert summary.threshold_exceed_ratio == pytest.approx(expected["threshold_exceed_ratio"], rel=1e-6)


def test_invalid_inputs():
    analyzer = LatencyAnalyzerFast()
    invalid_case = next(case for case in TEST_DATA["cases"] if case["type"] == "invalid")
    with pytest.raises(ValueError):
        analyzer.analyze(_expanded_payload(invalid_case["payload"]))


def test_performance_improvement():
    optimized = LatencyAnalyzerFast()
    baseline = _baseline_analyzer()
    stress_case = next(case for case in TEST_DATA["cases"] if case["type"] == "stress")
    payload = _expanded_payload(stress_case["payload"])
    expectation = stress_case["expected_performance"]

    _ensure_paths()

    start_baseline = time.perf_counter()
    baseline_summary = baseline.analyze(payload)
    baseline_duration = time.perf_counter() - start_baseline

    start_opt = time.perf_counter()
    opt_summary = optimized.analyze(payload)
    optimized_duration = time.perf_counter() - start_opt

    speedup = baseline_duration / optimized_duration if optimized_duration > 0 else float("inf")

    with LOG_PATH.open("w", encoding="utf-8") as log_file:
        log_file.write("Stress test summary (optimized)\n")
        log_file.write(json.dumps({
            "baseline_duration": baseline_duration,
            "optimized_duration": optimized_duration,
            "speedup": speedup,
            "optimized_average": opt_summary.average,
        }, indent=2))
        log_file.write("\n")

    with PERF_PATH.open("w", encoding="utf-8") as perf_file:
        perf_file.write(json.dumps({
            "baseline_duration": baseline_duration,
            "optimized_duration": optimized_duration,
            "speedup": speedup,
            "expected_min_speedup": expectation["minimum_speedup"],
        }))

    assert optimized_duration < baseline_duration
    assert speedup >= expectation["minimum_speedup"]
    assert baseline_summary.average == pytest.approx(opt_summary.average, rel=1e-6)
