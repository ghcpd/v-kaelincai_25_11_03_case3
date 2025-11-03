import json
from pathlib import Path
from typing import Any, Dict, Iterable, List

import pytest

from project_a.src.original_code import LatencyAnalyzer


ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = ROOT / "test_data.json"


def load_cases() -> List[Dict[str, Any]]:
    with DATA_FILE.open("r", encoding="utf-8") as fh:
        payload = json.load(fh)
    return payload["cases"]


def build_requests(spec: Dict[str, Any]) -> Iterable[Dict[str, Any]]:
    data_type = spec.get("type")
    if data_type == "explicit":
        return spec["records"]
    if data_type == "synthetic_uniform":
        num_endpoints = spec["num_endpoints"]
        per_endpoint = spec["requests_per_endpoint"]
        base = spec["base_latency"]
        cycle = spec["noise_cycle"]
        records = []
        cycle_len = len(cycle)
        for idx in range(num_endpoints):
            for order in range(per_endpoint):
                latency = base + idx + cycle[order % cycle_len]
                records.append({
                    "endpoint": f"endpoint_{idx}",
                    "latency_ms": latency,
                })
        return records
    if data_type == "non_iterable":
        return spec["records"]  # used for negative tests
    raise ValueError(f"Unknown data type: {data_type}")


@pytest.mark.parametrize("case", [c for c in load_cases() if "error" not in c["expected"]])
def test_top_k_matches_expected(case: Dict[str, Any]) -> None:
    analyzer = LatencyAnalyzer()
    requests = build_requests(case["data"])
    result = analyzer.top_k_slowest_endpoints(requests, case["k"])

    expected_pairs = [
        (entry["endpoint"], pytest.approx(entry["average_latency"], rel=1e-6))
        for entry in case["expected"]["top_endpoints"]
    ]
    actual_pairs = result["top_endpoints"]

    assert len(actual_pairs) == len(expected_pairs[: case["k"]])
    for actual, expected in zip(actual_pairs, expected_pairs):
        assert actual[0] == expected[0]
        assert actual[1] == expected[1]

    assert result["operations"] >= case["expected"]["operation_ceiling"]
    assert result["runtime_ms"] > 0
    assert set(result["averages"]).issuperset({ep for ep, _ in actual_pairs})


@pytest.mark.parametrize("case", [c for c in load_cases() if "error" in c["expected"]])
def test_invalid_inputs_raise(case: Dict[str, Any]) -> None:
    analyzer = LatencyAnalyzer()
    if case["data"]["type"] == "non_iterable":
        # Force passing dictionary directly to trigger validation failure.
        requests = build_requests(case["data"])
    else:
        requests = build_requests(case["data"])
    with pytest.raises(ValueError) as exc:
        analyzer.top_k_slowest_endpoints(requests, case["k"])
    assert case["expected"]["error"] in str(exc.value)
