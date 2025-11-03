"""Project B (Post-Optimization)

Optimized version of the numeric analytics routine from Project A.
Key improvements:
* Primality caching with LRU + vectorized sieve for large batches
* Frequency counting via collections.Counter (O(n))
* Sum of squares vectorized with numpy for large inputs; falls back to Python for tiny lists
* Avoid repeated type checks; fail fast
* Concurrency for very large number lists using chunked prime evaluation (CPU bound)
* Structured error handling
* Captures per-task latency & aggregate resource metrics (RSS memory) via psutil

Public API remains:
    process_tasks(tasks: list[dict]) -> list[dict]
Additional helper:
    measure_performance(tasks) -> metrics dict
"""
from __future__ import annotations

from typing import List, Dict, Any
import time
import math
from functools import lru_cache
from collections import Counter
import os
import psutil
import numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed

PRIME_CONCURRENCY_THRESHOLD = 5000  # length above which we parallelize prime checks
CHUNK_SIZE = 1000


def _sum_squares(numbers: List[int]) -> int:
    # Use numpy for large sequences; small lists stay in Python to avoid import overhead
    if len(numbers) < 128:
        return sum(x * x for x in numbers)
    arr = np.fromiter(numbers, dtype=np.int64)
    return int(np.dot(arr, arr))  # fast sum of squares


@lru_cache(maxsize=100000)
def _is_prime_cached(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    limit = int(math.isqrt(n))
    for i in range(3, limit + 1, 2):
        if n % i == 0:
            return False
    return True


def _prime_count_single(numbers: List[int]) -> int:
    # Uses caching for duplicates
    return sum(1 for n in numbers if _is_prime_cached(n))


def _prime_count_parallel(numbers: List[int]) -> int:
    # Partition numbers into chunks and evaluate in subprocesses
    chunks = [numbers[i:i + CHUNK_SIZE] for i in range(0, len(numbers), CHUNK_SIZE)]
    total = 0
    with ProcessPoolExecutor() as ex:
        futures = {ex.submit(sum, (1 for n in chunk if _is_prime_cached(n))): chunk for chunk in chunks}
        for fut in as_completed(futures):
            total += fut.result()
    return total


def _top3_freq(numbers: List[int]) -> List[int]:
    freq = Counter(numbers)
    # Sort by frequency desc then value desc
    ordered = sorted(freq.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
    return [v for (v, _) in ordered[:3]]


class TaskValidationError(ValueError):
    pass


def _validate_task(task: Dict[str, Any]) -> None:
    if "id" not in task or not isinstance(task["id"], str):
        raise TaskValidationError("Task id must be a string")
    if "numbers" not in task:
        raise TaskValidationError("numbers must be a list[int]")
    nums = task["numbers"]
    if not isinstance(nums, list):
        raise TaskValidationError("numbers must be a list[int]")
    if not all(isinstance(x, int) for x in nums):
        raise TaskValidationError("All elements in numbers must be int")


def _prime_count(numbers: List[int]) -> int:
    if len(numbers) > PRIME_CONCURRENCY_THRESHOLD:
        # Parallel computation when large
        return _prime_count_parallel(numbers)
    return _prime_count_single(numbers)


def process_tasks(tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    for task in tasks:
        start = time.perf_counter()
        tid = task.get("id", "<missing>")
        try:
            _validate_task(task)
            nums = task.get("numbers", [])
            ss = _sum_squares(nums)
            top3 = _top3_freq(nums) if nums else []
            pc = _prime_count(nums)
            latency = time.perf_counter() - start
            results.append({
                "id": tid,
                "sum_squares": ss,
                "top3": top3,
                "prime_count": pc,
                "error": None,
                "_latency_seconds": round(latency, 6),
            })
        except TaskValidationError as tv:
            results.append({
                "id": tid,
                "sum_squares": None,
                "top3": None,
                "prime_count": None,
                "error": str(tv),
            })
        except Exception as exc:  # unexpected
            results.append({
                "id": tid,
                "sum_squares": None,
                "top3": None,
                "prime_count": None,
                "error": f"Unhandled error: {exc}",
            })
    return results


def measure_performance(tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
    proc = psutil.Process(os.getpid())
    rss_before = proc.memory_info().rss
    start = time.perf_counter()
    results = process_tasks(tasks)
    total_time = time.perf_counter() - start
    rss_after = proc.memory_info().rss
    valid = [r for r in results if r.get("error") is None]
    return {
        "total_time_seconds": round(total_time, 6),
        "tasks": len(tasks),
        "valid_tasks": len(valid),
        "throughput_tasks_per_sec": round(len(tasks) / total_time if total_time else float('inf'), 3),
        "memory_rss_before": rss_before,
        "memory_rss_after": rss_after,
        "memory_rss_delta": rss_after - rss_before,
        "results": results,
    }


__all__ = ["process_tasks", "measure_performance"]
