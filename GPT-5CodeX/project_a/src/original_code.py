from __future__ import annotations

from typing import Any, Dict, Iterable, List


class LatencyValidationError(ValueError):
    """Raised when the latency analysis payload cannot be validated."""


class LatencyComputationError(RuntimeError):
    """Raised when latency statistics cannot be produced for a valid payload."""


def _ensure_iterable(value: Any, *, name: str) -> Iterable[Any]:
    if isinstance(value, (list, tuple)):
        return value
    raise LatencyValidationError(f"Expected '{name}' to be a list or tuple; received {type(value)!r}.")


def _validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    if not isinstance(payload, dict):
        raise LatencyValidationError("Payload must be a dictionary.")

    latencies_raw = payload.get("latencies")
    window_size = payload.get("window_size")
    percentiles_raw = payload.get("percentiles", [])

    latencies: List[float] = []
    for idx, raw_value in enumerate(_ensure_iterable(latencies_raw, name="latencies")):
        if not isinstance(raw_value, (int, float)):
            raise LatencyValidationError(f"Latency at position {idx} is not numeric: {raw_value!r}")
        if raw_value < 0:
            raise LatencyValidationError(f"Latency values must be non-negative; received {raw_value!r}.")
        latencies.append(float(raw_value))

    if not latencies:
        raise LatencyValidationError("Latency list cannot be empty.")

    if not isinstance(window_size, int):
        raise LatencyValidationError("Window size must be an integer.")
    if window_size <= 0:
        raise LatencyValidationError("Window size must be greater than zero.")
    if window_size > len(latencies):
        raise LatencyValidationError(
            "Window size cannot exceed the number of latency samples available."
        )

    percentiles: List[int] = []
    for idx, percentile in enumerate(_ensure_iterable(percentiles_raw, name="percentiles")):
        if not isinstance(percentile, (int, float)):
            raise LatencyValidationError(
                f"Percentile value at position {idx} must be numeric; received {percentile!r}."
            )
        percentile_int = int(percentile)
        if percentile_int < 0 or percentile_int > 100:
            raise LatencyValidationError(
                f"Percentile values must fall between 0 and 100 inclusive; received {percentile_int}."
            )
        percentiles.append(percentile_int)

    return {
        "latencies": latencies,
        "window_size": window_size,
        "percentiles": percentiles,
    }


def _nearest_rank(sorted_values: List[float], percentile: int) -> float:
    if not sorted_values:
        raise LatencyComputationError("Cannot compute percentile on empty dataset.")
    if percentile <= 0:
        return sorted_values[0]
    if percentile >= 100:
        return sorted_values[-1]
    rank = int((percentile / 100) * len(sorted_values))
    if (percentile / 100) * len(sorted_values) != rank:
        rank += 1
    if rank <= 0:
        rank = 1
    if rank > len(sorted_values):
        rank = len(sorted_values)
    return sorted_values[rank - 1]


def analyze_latency(payload: Dict[str, Any]) -> Dict[str, Any]:
    validated = _validate_payload(payload)
    latencies = validated["latencies"]
    window_size = validated["window_size"]
    percentiles = validated["percentiles"]

    count = len(latencies)
    overall_average = sum(latencies) / count
    # Naive percentile calculation re-sorts the dataset for every query.
    percentile_results: Dict[str, float] = {}
    for percentile in percentiles:
        percentile_results[f"p{percentile}"] = float(
            _nearest_rank(sorted(latencies), percentile)
        )

    # Naive moving window calculations recompute slice aggregates each iteration.
    averages: List[float] = []
    minimums: List[float] = []
    maximums: List[float] = []
    for start in range(0, count - window_size + 1):
        window = latencies[start : start + window_size]
        averages.append(sum(window) / window_size)
        minimums.append(min(window))
        maximums.append(max(window))

    median = _nearest_rank(sorted(latencies), 50)

    return {
        "overall": {
            "count": count,
            "average": round(overall_average, 6),
            "median": float(median),
            "percentiles": percentile_results,
        },
        "rolling_window": {
            "window_size": window_size,
            "averages": [round(value, 6) for value in averages],
            "minimums": [float(value) for value in minimums],
            "maximums": [float(value) for value in maximums],
        },
        "metadata": {
            "analysis": "latency_profile_baseline",
            "percentiles_requested": sorted(percentiles),
        },
    }


__all__ = [
    "analyze_latency",
    "LatencyValidationError",
    "LatencyComputationError",
]
