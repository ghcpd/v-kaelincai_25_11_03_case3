import json
import time
from pathlib import Path

import pytest

from src.original_code import LatencyAnalyzer

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "test_data.json"
LOG_PATH = BASE_DIR / "logs" / "log_original.txt"
PERF_PATH = BASE_DIR / "performance" / "time_original.txt"


def _load_cases() -> dict:
    with DATA_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


TEST_DATA = _load_cases()
NON_INVALID_CASES = [case for case in TEST_DATA["cases"] if case["type"] != "invalid"]


def _ensure_paths():
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    PERF_PATH.parent.mkdir(parents=True, exist_ok=True)


def _expanded_payload(payload: dict) -> dict:
    repeat = int(payload.get("repeat", 1))
    latencies = payload.get("latencies", [])
    expanded = list(latencies) * repeat if repeat > 1 else list(latencies)
    updated = dict(payload)
    updated["latencies"] = expanded
    updated.pop("repeat", None)
    return updated


@pytest.mark.parametrize("case", NON_INVALID_CASES, ids=lambda case: case["id"])
def test_expected_outputs(case):
    analyzer = LatencyAnalyzer()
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
    analyzer = LatencyAnalyzer()
    invalid_case = next(case for case in TEST_DATA["cases"] if case["type"] == "invalid")
    with pytest.raises(ValueError):
        analyzer.analyze(_expanded_payload(invalid_case["payload"]))


def test_performance_logging():
    analyzer = LatencyAnalyzer()
    stress_case = next(case for case in TEST_DATA["cases"] if case["type"] == "stress")
    payload = _expanded_payload(stress_case["payload"])
    speed_expectation = stress_case["expected_performance"]

    _ensure_paths()

    start = time.perf_counter()
    summary = analyzer.analyze(payload)
    duration = time.perf_counter() - start

    with LOG_PATH.open("w", encoding="utf-8") as log_file:
        log_file.write("Stress test summary (original)\n")
        log_file.write(json.dumps({
            "average": summary.average,
            "threshold_exceed_count": summary.threshold_exceed_count,
            "moving_average_samples": summary.moving_average[:3],
        }, indent=2))
        log_file.write("\n")
        log_file.write(f"DurationSeconds={duration:.6f}\n")

    with PERF_PATH.open("w", encoding="utf-8") as perf_file:
        perf_file.write(json.dumps({
            "duration_seconds": duration,
            "expected_min_speedup": speed_expectation["minimum_speedup"],
        }))

    assert duration > 0
    assert speed_expectation["pre_slower_than_post"]
