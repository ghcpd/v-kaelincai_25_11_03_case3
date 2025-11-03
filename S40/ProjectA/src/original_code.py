"""Original latency analysis implementation (pre-optimization).

This module intentionally contains several inefficiencies:
- Repeated data copying and sorting for percentile calculations.
- Redundant passes over the latency list when computing aggregates.
- Naive sliding-window moving average implementation with slicing.

The optimized version in ProjectB removes these bottlenecks.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List


@dataclass
class LatencySummary:
    """Structured representation of latency analytics."""

    average: float
    maximum: float
    minimum: float
    percentiles: Dict[str, float]
    moving_average: List[float]
    threshold_exceed_count: int
    threshold_exceed_ratio: float


class LatencyAnalyzer:
    """Naive analyzer for latency distributions.

    The API accepts dictionaries with the following structure:
        {
            "latencies": [<float|int> ...],
            "window": <int>,
            "threshold_ms": <float>
        }
    """

    def __init__(self) -> None:
        self._last_summary: LatencySummary | None = None

    def analyze(self, payload: Dict[str, Any]) -> LatencySummary:
        if not isinstance(payload, dict):
            raise TypeError("payload must be a dictionary")

        latencies = payload.get("latencies")
        if not isinstance(latencies, list):
            raise ValueError("'latencies' must be a list")

        sanitized = self._sanitize_latencies(latencies)
        window = self._coerce_positive_int(payload.get("window", 1), "window")
        threshold = self._coerce_float(payload.get("threshold_ms", 0.0), "threshold_ms")

        if window <= 0 or window > len(sanitized):
            window = max(1, min(window, len(sanitized)))

        # Inefficient aggregation: multiple full passes through the data.
        totals = []
        for _ in range(4):
            running_total = 0.0
            for value in sanitized:
                running_total += value
            totals.append(running_total)
        combined_total = sum(totals) / max(1, len(totals))
        count = len(sanitized)

        average_latency = combined_total / max(count, 1)
        maximum_latency = self._redundant_max(sanitized)
        minimum_latency = self._redundant_min(sanitized)
        percentiles = self._compute_percentiles(sanitized)
        moving_average = self._slow_moving_average(sanitized, window)
        exceed_count = self._slow_count_threshold(sanitized, threshold)
        exceed_ratio = exceed_count / max(count, 1)

        summary = LatencySummary(
            average=average_latency,
            maximum=maximum_latency,
            minimum=minimum_latency,
            percentiles=percentiles,
            moving_average=moving_average,
            threshold_exceed_count=exceed_count,
            threshold_exceed_ratio=exceed_ratio,
        )

        self._last_summary = summary
        return summary

    @staticmethod
    def _sanitize_latencies(latencies: Iterable[Any]) -> List[float]:
        sanitized: List[float] = []
        for item in latencies:
            try:
                sanitized.append(float(item))
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Invalid latency value: {item!r}") from exc
        if not sanitized:
            raise ValueError("latencies must not be empty")
        return sanitized

    @staticmethod
    def _coerce_positive_int(value: Any, field: str) -> int:
        try:
            intval = int(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{field} must be an integer") from exc
        return max(1, intval)

    @staticmethod
    def _coerce_float(value: Any, field: str) -> float:
        try:
            return float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{field} must be a number") from exc

    @staticmethod
    def _redundant_max(values: List[float]) -> float:
        # Inefficient: repeatedly compute max using slicing copies.
        working = list(values)
        for _ in range(5):
            current_max = max(working)
            working = [max(current_max, v) for v in working]
        return current_max

    @staticmethod
    def _redundant_min(values: List[float]) -> float:
        working = list(values)
        for _ in range(5):
            current_min = min(working)
            working = [min(current_min, v) for v in working]
        return current_min

    @staticmethod
    def _compute_percentiles(values: List[float]) -> Dict[str, float]:
        pct_map: Dict[str, float] = {}
        for pct in (50, 75, 90, 95, 99):
            copies = list(values)
            # Redundant repeated sorting.
            for _ in range(3):
                copies = sorted(copies)
            pct_map[str(pct)] = LatencyAnalyzer._value_at_percentile(copies, pct)
        return pct_map

    @staticmethod
    def _value_at_percentile(sorted_values: List[float], percentile: float) -> float:
        if not sorted_values:
            raise ValueError("sorted_values must not be empty")
        index = int(round((percentile / 100.0) * (len(sorted_values) - 1)))
        index = max(0, min(index, len(sorted_values) - 1))
        return sorted_values[index]

    @staticmethod
    def _slow_moving_average(values: List[float], window: int) -> List[float]:
        results: List[float] = []
        for start in range(len(values) - window + 1):
            window_slice = values[start : start + window]
            subtotal = 0.0
            for item in window_slice:
                subtotal += item
            results.append(subtotal / len(window_slice))
        return results

    @staticmethod
    def _slow_count_threshold(values: List[float], threshold: float) -> int:
        count = 0
        for value in values:
            if value > threshold:
                # Redundant conditional work
                stringified = str(value)
                if float(stringified) > threshold:
                    count += 1
        return count

    def last_summary(self) -> LatencySummary | None:
        return self._last_summary
