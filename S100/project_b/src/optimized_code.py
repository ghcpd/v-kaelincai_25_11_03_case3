"""Optimised latency analysis for Project B.

The optimised workflow replaces the quadratic aggregation in Project A with a
single-pass accumulation followed by a heap selection. Complexity drops from
O(n^2) to O(n log k) while preserving instrumentation for evaluation.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, Iterable, List, Sequence, Tuple
import heapq
import math
import time


RequestRecord = Dict[str, Any]
ResultTuple = Tuple[str, float]


class OptimizedLatencyAnalyzer:
    """Efficient computation of slowest endpoints from latency traces."""

    def __init__(self) -> None:
        self.last_operations: int = 0
        self.last_runtime_ms: float = 0.0

    def top_k_slowest_endpoints(
        self, requests: Sequence[RequestRecord], k: int
    ) -> Dict[str, Any]:
        validated = self._validate_requests(requests, k)
        start = time.perf_counter()

        totals: Dict[str, float] = defaultdict(float)
        counts: Dict[str, int] = defaultdict(int)
        operations = 0

        for record in validated:
            endpoint = record["endpoint"]
            latency = float(record["latency_ms"])
            totals[endpoint] += latency
            counts[endpoint] += 1
            operations += 1

        averages = {endpoint: totals[endpoint] / counts[endpoint] for endpoint in totals}

        # Heap-based k selection keeps ordering stable for the required subset.
        top_items: List[ResultTuple] = heapq.nlargest(
            k, averages.items(), key=lambda item: item[1]
        )

        elapsed_ms = (time.perf_counter() - start) * 1000
        # Account for the additional computations performed during heap selection.
        operations += len(averages) + max(len(averages) - k, 0)

        self.last_operations = operations
        self.last_runtime_ms = elapsed_ms

        return {
            "top_endpoints": top_items,
            "operations": operations,
            "runtime_ms": elapsed_ms,
            "averages": averages,
        }

    def summary(self, requests: Sequence[RequestRecord]) -> Dict[str, Any]:
        """Provide aggregated stats useful for dashboards and tests."""
        validated = self._validate_requests(requests, 1)
        totals: Dict[str, float] = defaultdict(float)
        counts: Dict[str, int] = defaultdict(int)
        for record in validated:
            endpoint = record["endpoint"]
            latency = float(record["latency_ms"])
            totals[endpoint] += latency
            counts[endpoint] += 1
        averages = {endpoint: totals[endpoint] / counts[endpoint] for endpoint in totals}
        return {
            "averages": averages,
            "overall_mean": math.fsum(totals.values()) / sum(counts.values()),
            "records": len(validated),
        }

    def _validate_requests(
        self, requests: Sequence[RequestRecord], k: int
    ) -> List[RequestRecord]:
        if not isinstance(k, int) or k <= 0:
            raise ValueError("k must be a positive integer")
        if not isinstance(requests, Iterable):
            raise ValueError("requests must be an iterable of mappings")

        normalized: List[RequestRecord] = []
        for item in requests:
            if not isinstance(item, dict):
                raise ValueError("Each request must be a mapping")
            if "endpoint" not in item or "latency_ms" not in item:
                raise ValueError("Missing endpoint or latency_ms field")
            endpoint = item["endpoint"]
            latency = item["latency_ms"]
            if not isinstance(endpoint, str) or not endpoint:
                raise ValueError("endpoint must be a non-empty string")
            try:
                latency_value = float(latency)
            except (TypeError, ValueError) as exc:
                raise ValueError("latency_ms must be numeric") from exc
            if latency_value < 0:
                raise ValueError("latency_ms must be non-negative")
            normalized.append({"endpoint": endpoint, "latency_ms": latency_value})

        if not normalized:
            raise ValueError("No request records provided")

        unique = {entry["endpoint"] for entry in normalized}
        if len(unique) < k:
            raise ValueError("k cannot exceed the number of unique endpoints")
        return normalized


__all__ = ["OptimizedLatencyAnalyzer", "RequestRecord", "ResultTuple"]
