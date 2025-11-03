from __future__ import annotations

from collections import deque
from typing import Any, Deque, Dict, Iterable, List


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
        "percentiles": sorted(set(percentiles)),
    }


def _nearest_rank(sorted_values: List[float], percentile: int) -> float:
    if not sorted_values:
        raise LatencyComputationError("Cannot compute percentile on empty dataset.")
    if percentile <= 0:
        return sorted_values[0]
    if percentile >= 100:
        return sorted_values[-1]
    position = percentile / 100 * len(sorted_values)
    rank = int(position)
    if position != rank:
        rank += 1
    if rank <= 0:
        rank = 1
    if rank > len(sorted_values):
        rank = len(sorted_values)
    return sorted_values[rank - 1]


def _rolling_min_max(values: List[float], window: int) -> tuple[List[float], List[float]]:
    min_queue: Deque[int] = deque()
    max_queue: Deque[int] = deque()
    minimums: List[float] = []
    maximums: List[float] = []

    for idx, value in enumerate(values):
        while min_queue and min_queue[0] <= idx - window:
            min_queue.popleft()
        while max_queue and max_queue[0] <= idx - window:
            max_queue.popleft()

        while min_queue and values[min_queue[-1]] >= value:
            min_queue.pop()
        min_queue.append(idx)

        while max_queue and values[max_queue[-1]] <= value:
            max_queue.pop()
        max_queue.append(idx)

        if idx >= window - 1:
            minimums.append(values[min_queue[0]])
            maximums.append(values[max_queue[0]])

    return minimums, maximums


def analyze_latency(payload: Dict[str, Any]) -> Dict[str, Any]:
    validated = _validate_payload(payload)
    latencies = validated["latencies"]
    window_size = validated["window_size"]
    percentiles = validated["percentiles"]

    count = len(latencies)

    # Prefix sums allow O(1) moving averages.
    prefix: List[float] = [0.0]
    for value in latencies:
        prefix.append(prefix[-1] + value)

    rolling_averages: List[float] = []
    for end in range(window_size, count + 1):
        start = end - window_size
        total = prefix[end] - prefix[start]
        rolling_averages.append(total / window_size)

    minimums, maximums = _rolling_min_max(latencies, window_size)

    sorted_values = sorted(latencies)
    percentile_results = {
        f"p{percentile}": float(_nearest_rank(sorted_values, percentile))
        for percentile in percentiles
    }

    average = prefix[-1] / count
    median = _nearest_rank(sorted_values, 50)

    return {
        "overall": {
            "count": count,
            "average": round(average, 6),
            "median": float(median),
            "percentiles": percentile_results,
        },
        "rolling_window": {
            "window_size": window_size,
            "averages": [round(value, 6) for value in rolling_averages],
            "minimums": [float(value) for value in minimums],
            "maximums": [float(value) for value in maximums],
        },
        "metadata": {
            "analysis": "latency_profile_optimized",
            "percentiles_requested": percentiles,
        },
    }


__all__ = [
    "analyze_latency",
    "LatencyValidationError",
    "LatencyComputationError",
]
