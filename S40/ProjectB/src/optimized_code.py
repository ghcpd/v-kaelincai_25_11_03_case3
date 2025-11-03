"""Optimized latency analysis implementation.

Key optimizations relative to ProjectA:
- Single-pass sanitisation that preallocates values.
- Prefix-sum based moving average (O(n) instead of O(n * window)).
- Percentiles computed from a single shared sorted copy.
- Vectorised-style computations powered by Python built-ins to minimise Python-level loops.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List


@dataclass
class LatencySummary:
    average: float
    maximum: float
    minimum: float
    percentiles: Dict[str, float]
    moving_average: List[float]
    threshold_exceed_count: int
    threshold_exceed_ratio: float


class LatencyAnalyzerFast:
    """Efficient latency analyzer for API performance datasets."""

    def __init__(self) -> None:
        self._last_summary: LatencySummary | None = None

    def analyze(self, payload: Dict[str, Any]) -> LatencySummary:
        if not isinstance(payload, dict):
            raise TypeError("payload must be a dictionary")

        latencies = payload.get("latencies")
        if not isinstance(latencies, Iterable):
            raise ValueError("'latencies' must be an iterable of numeric values")

        sanitized = self._sanitize(latencies)
        if not sanitized:
            raise ValueError("latencies must not be empty")

        window = self._coerce_positive_int(payload.get("window", 1))
        threshold = self._coerce_float(payload.get("threshold_ms", 0.0))

        if window <= 0 or window > len(sanitized):
            window = max(1, min(window, len(sanitized)))

        total = math.fsum(sanitized)
        count = len(sanitized)
        avg = total / count
        minimum = min(sanitized)
        maximum = max(sanitized)

        sorted_copy = sorted(sanitized)
        percentiles = {
            str(pct): self._percentile(sorted_copy, pct)
            for pct in (50, 75, 90, 95, 99)
        }

        moving_avg = self._moving_average_prefix(sanitized, window)
        exceed = sum(1 for value in sanitized if value > threshold)
        exceed_ratio = exceed / count

        summary = LatencySummary(
            average=avg,
            maximum=maximum,
            minimum=minimum,
            percentiles=percentiles,
            moving_average=moving_avg,
            threshold_exceed_count=exceed,
            threshold_exceed_ratio=exceed_ratio,
        )

        self._last_summary = summary
        return summary

    @staticmethod
    def _sanitize(latencies: Iterable[Any]) -> List[float]:
        sanitized: List[float] = []
        append = sanitized.append
        for item in latencies:
            try:
                append(float(item))
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Invalid latency value: {item!r}") from exc
        return sanitized

    @staticmethod
    def _coerce_positive_int(value: Any) -> int:
        try:
            intval = int(value)
        except (TypeError, ValueError) as exc:
            raise ValueError("window must be an integer") from exc
        return max(1, intval)

    @staticmethod
    def _coerce_float(value: Any) -> float:
        try:
            return float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError("threshold_ms must be numeric") from exc

    @staticmethod
    def _percentile(sorted_values: List[float], percentile: float) -> float:
        if not sorted_values:
            raise ValueError("sorted_values must not be empty")
        index = int(round((percentile / 100.0) * (len(sorted_values) - 1)))
        if index < 0:
            index = 0
        elif index >= len(sorted_values):
            index = len(sorted_values) - 1
        return sorted_values[index]

    @staticmethod
    def _moving_average_prefix(values: List[float], window: int) -> List[float]:
        prefix = [0.0]
        append = prefix.append
        running = 0.0
        for value in values:
            running += value
            append(running)
        result_len = max(0, len(values) - window + 1)
        if result_len <= 0:
            return []
        return [
            (prefix[i + window] - prefix[i]) / window
            for i in range(result_len)
        ]

    def last_summary(self) -> LatencySummary | None:
        return self._last_summary
