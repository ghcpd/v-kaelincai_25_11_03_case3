"""Baseline implementation for latency analysis.

This module intentionally uses an inefficient strategy to surface
performance hot spots so that the post-optimization project can
improve upon it.
"""
from __future__ import annotations

from typing import Any, Dict, Iterable, List, Sequence, Tuple
import time


RequestRecord = Dict[str, Any]
ResultTuple = Tuple[str, float]


class LatencyAnalyzer:
    """Naive latency aggregation for HTTP endpoints.

    The implementation recalculates statistics for every entry by scanning
    the entire request collection each time, yielding quadratic behaviour.
    Instrumentation captures the number of inner loop iterations so tests can
    assert deterministic complexity improvements later on.
    """

    def __init__(self) -> None:
        self.last_operations: int = 0
        self.last_runtime_ms: float = 0.0

    def top_k_slowest_endpoints(
        self, requests: Sequence[RequestRecord], k: int
    ) -> Dict[str, Any]:
        """Return the k endpoints with the highest average latency.

        Parameters
        ----------
        requests: sequence of mapping objects with ``endpoint`` and ``latency_ms``.
        k: number of endpoints to return.

        Returns
        -------
        Dict[str, Any]
            A payload containing the ``top_endpoints`` list (pairs of endpoint and
            average latency), ``operations`` counter, ``runtime_ms`` duration, and
            per-endpoint averages.
        """

        validated = self._validate_requests(requests, k)
        start = time.perf_counter()

        averages: Dict[str, float] = {}
        operations = 0

        for record in validated:
            endpoint = record["endpoint"]
            total = 0.0
            count = 0
            for inner in validated:
                operations += 1
                if inner["endpoint"] == endpoint:
                    total += float(inner["latency_ms"])
                    count += 1
            if count == 0:
                continue
            averages[endpoint] = total / count

        sorted_items: List[ResultTuple] = sorted(
            averages.items(), key=lambda item: item[1], reverse=True
        )
        top = sorted_items[:k]

        elapsed_ms = (time.perf_counter() - start) * 1000
        self.last_operations = operations
        self.last_runtime_ms = elapsed_ms

        return {
            "top_endpoints": top,
            "operations": operations,
            "runtime_ms": elapsed_ms,
            "averages": averages,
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
            except (TypeError, ValueError) as exc:  # pragma: no cover - explicit message
                raise ValueError("latency_ms must be numeric") from exc
            if latency_value < 0:
                raise ValueError("latency_ms must be non-negative")
            normalized.append({"endpoint": endpoint, "latency_ms": latency_value})

        if not normalized:
            raise ValueError("No request records provided")

        unique_endpoints = {entry["endpoint"] for entry in normalized}
        if len(unique_endpoints) < k:
            raise ValueError("k cannot exceed the number of unique endpoints")
        return normalized


__all__ = ["LatencyAnalyzer", "RequestRecord", "ResultTuple"]
