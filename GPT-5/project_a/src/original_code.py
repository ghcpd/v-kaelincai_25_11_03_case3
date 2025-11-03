"""Project A (Pre-Optimization)

Naive implementation of a batch numeric analytics routine used for performance
optimization comparison. This file intentionally contains inefficient code:

* Recomputes primality for every number (no caching, repeated work for duplicates)
* Uses an O(n^2) frequency counting strategy for top-k instead of a hash map
* Performs sum of squares using Python loops instead of vectorization
* Lacks error handling abstractions / uses broad exceptions
* Contains unnecessary conversions and branching

Public API: process_tasks(tasks: list[dict]) -> list[dict]
Each task dict must have:
    {
       "id": str,
       "numbers": list[int]
    }

Output for valid task:
    {
       "id": str,
       "sum_squares": int,
       "top3": list[int],  # frequency desc then value desc
       "prime_count": int,
       "error": None
    }

For invalid tasks, returns structure with error message and numeric fields = None.
"""

from __future__ import annotations

from typing import List, Dict, Any
import time


def _is_prime_naive(n: int) -> bool:
    """Very naive primality test; intentionally inefficient.
    Checks divisibility up to n-1.
    """
    if n < 2:
        return False
    # Inefficient: loops all the way instead of sqrt(n)
    for i in range(2, n):
        if n % i == 0:
            return False
    return True


def _sum_squares(numbers: List[int]) -> int:
    total = 0
    # Inefficient manual loop
    for x in numbers:
        total += x * x
    return total


def _top3_freq(numbers: List[int]) -> List[int]:
    """Compute top-3 most frequent numbers using an O(n^2) strategy.
    For each distinct value we count occurrences by scanning the entire list.
    Tie-breaking: higher numeric value preferred when frequencies equal.
    """
    distinct: List[int] = []
    for x in numbers:
        if x not in distinct:  # O(n)
            distinct.append(x)
    # Build frequency list with repeated scans (O(d * n))
    freq_pairs: List[tuple[int, int]] = []  # (value, count)
    for v in distinct:
        count = 0
        for candidate in numbers:  # full scan each time
            if candidate == v:
                count += 1
        freq_pairs.append((v, count))
    # Sort manually (bubble sort) by count desc then value desc - O(d^2)
    n = len(freq_pairs)
    for i in range(n):
        for j in range(0, n - i - 1):
            a = freq_pairs[j]
            b = freq_pairs[j + 1]
            swap = False
            if b[1] > a[1]:
                swap = True
            elif b[1] == a[1] and b[0] > a[0]:
                swap = True
            if swap:
                freq_pairs[j], freq_pairs[j + 1] = freq_pairs[j + 1], freq_pairs[j]
    top = [v for (v, _) in freq_pairs[:3]]
    return top


def _prime_count(numbers: List[int]) -> int:
    count = 0
    for n in numbers:
        if _is_prime_naive(n):  # repeated expensive checks for duplicates
            count += 1
    return count


def process_tasks(tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Process a batch of task dicts.

    Each task must contain keys 'id' and 'numbers'. Errors are reported inline.
    """
    results: List[Dict[str, Any]] = []
    for task in tasks:
        start = time.perf_counter()
        tid = task.get("id")
        numbers = task.get("numbers")
        if not isinstance(tid, str):
            results.append({
                "id": tid if tid is not None else "<missing>",
                "sum_squares": None,
                "top3": None,
                "prime_count": None,
                "error": "Task id must be a string"
            })
            continue
        if not isinstance(numbers, list):
            results.append({
                "id": tid,
                "sum_squares": None,
                "top3": None,
                "prime_count": None,
                "error": "numbers must be a list[int]"
            })
            continue
        # Validate contents (inefficient repeated type checks)
        for x in numbers:
            if not isinstance(x, int):
                results.append({
                    "id": tid,
                    "sum_squares": None,
                    "top3": None,
                    "prime_count": None,
                    "error": "All elements in numbers must be int"
                })
                break
        else:
            try:
                ss = _sum_squares(numbers)
                top3 = _top3_freq(numbers) if numbers else []
                pc = _prime_count(numbers)
                elapsed = time.perf_counter() - start  # captured but not stored per spec
                results.append({
                    "id": tid,
                    "sum_squares": ss,
                    "top3": top3,
                    "prime_count": pc,
                    "error": None,
                    "_latency_seconds": round(elapsed, 6),
                })
            except Exception as exc:  # broad catch (inefficient / opaque)
                results.append({
                    "id": tid,
                    "sum_squares": None,
                    "top3": None,
                    "prime_count": None,
                    "error": f"Unhandled error: {exc}",
                })
    return results


def measure_performance(tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Simple performance harness for Project A.
    Returns aggregate timing and throughput metrics (naive measurement)."""
    start = time.perf_counter()
    results = process_tasks(tasks)
    end = time.perf_counter()
    total_time = end - start
    valid = [r for r in results if r.get("error") is None]
    return {
        "total_time_seconds": round(total_time, 6),
        "tasks": len(tasks),
        "valid_tasks": len(valid),
        "throughput_tasks_per_sec": round(len(tasks) / total_time if total_time else float('inf'), 3),
        "results": results,
    }


__all__ = ["process_tasks", "measure_performance"]
