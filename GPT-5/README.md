# Performance Optimization Evaluation

## Overview
This workspace contains two Python projects used to evaluate performance optimization capabilities:

* **Project A (Pre-Optimization)**: A deliberately naive implementation performing numeric analytics on task batches.
* **Project B (Post-Optimization)**: An optimized implementation with algorithmic improvements, caching, vectorization, and optional parallelism.

Shared test cases are defined in the root-level `test_data.json`. Both projects process identical inputs and produce comparable outputs to validate correctness and measure performance changes.

## Scenario
Each task provides an `id` and a list of integers `numbers`. For valid tasks we compute:
* `sum_squares`: Sum of each number squared.
* `top3`: Top 3 most frequent numbers (ties resolved by choosing higher numeric values when frequencies match).
* `prime_count`: Total count of prime values (duplicates counted individually).

Invalid tasks (missing `numbers` or wrong types) produce error outputs.

## Optimization Techniques (Project B)
1. Algorithmic improvements: Replaced O(n^2) frequency counting with `collections.Counter` (O(n)).
2. Caching: LRU caching for primality checks eliminates redundant work for duplicates.
3. Vectorization: Uses NumPy for sum of squares for large sequences.
4. Improved primality test: Trial division up to sqrt(n) with even number shortcut.
5. Concurrency: Parallel prime counting for very large inputs (threshold-based) using `ProcessPoolExecutor`.
6. Resource metrics: Captures RSS memory usage (psutil) before/after processing.

## Test Data
`test_data.json` includes five scenarios:
1. `small`: Basic correctness.
2. `large_range`: Large sequential input (1..2000) stressing iteration and prime counting.
3. `many_duplicates`: Heavy duplication to highlight caching benefits.
4. `missing_numbers`: Malformed task missing numbers list.
5. `wrong_type_numbers`: Type error (string instead of list).

## Directory Structure
```
project_a/
  src/original_code.py
  tests/test_original.py
  data/input_data.json
  logs/
  performance/
  requirements.txt
  setup.sh | setup.ps1
  run_tests.sh | run_tests.ps1
project_b/
  src/optimized_code.py
  tests/test_optimized.py
  data/test_data.json
  logs/
  performance/
  requirements_optimized.txt
  setup_optimized.sh | setup_optimized.ps1
  run_tests.sh | run_tests.ps1
compare_report.md
run_all.sh | run_all.ps1
generate_report.py
README.md
```

## Environment Setup
Two separate virtual environments are created for A and B. Project B adds NumPy and psutil.

### Linux / macOS / WSL
```bash
bash run_all.sh
```

### Windows PowerShell
```powershell
./run_all.ps1
```

This will:
1. Set up each project's environment.
2. Run tests & performance measurement.
3. Generate `compare_report.md` summarizing improvements.

## Expected Outputs
Each test run writes:
* Project A: `project_a/logs/log_original.txt` and `project_a/performance/time_original.txt`
* Project B: `project_b/logs/log_optimized.txt` and `project_b/performance/time_optimized.txt`
* Aggregated: `compare_report.md`

## Metrics
* Total processing time.
* Throughput (tasks/sec).
* Avg latency (per task) & p95 latency (optimized).
* Memory RSS delta (optimized only).
* Functional correctness pass/fail per task.

## Limitations
* Concurrency threshold is heuristic; very large inputs may benefit from tuning.
* Memory metrics are coarse; psutil RSS changes may reflect allocator behavior as much as algorithm improvements.
* The test data is modest; for deeper benchmarking consider synthetic generation with larger ranges and randomized duplicates.
* Parallel prime counting still relies on the cached single-process `_is_prime_cached` which may reduce cross-process efficiency, but remains illustrative.

## Extending the Experiment
* Add more tasks targeting extreme sizes (e.g. 1..100000) to amplify differences.
* Integrate pytest and parameterization for richer test reporting.
* Add memory profiling snapshots or tracemalloc summaries.
* Record CPU time (process.user + system) for more granular analysis.

## Common Pitfalls
* Forgetting to activate the correct virtual environment when running project-specific scripts.
* Misinterpreting `top3` ordering (frequency desc, then value desc).
* Expecting caching benefits on unique-only datasets (e.g. `large_range` has minimal duplicate reuse).

## Reproducibility
All dependencies are pinned implicitly by latest versions on installation; for strict reproducibility add explicit versions in requirements files (e.g., `numpy==1.26.4`).

## License
Example evaluation code generated for performance optimization benchmarking.
