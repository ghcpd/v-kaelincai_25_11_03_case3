# Performance Optimization Evaluation Harness

This workspace compares two latency-analysis implementations to highlight performance tuning techniques:

- **Project A** (`project_a/src/original_code.py`) presents a baseline analyzer that repeatedly sorts data and recalculates sliding-window statistics from scratch.
- **Project B** (`project_b/src/optimized_code.py`) applies algorithmic optimizations (prefix sums, monotonic queues, deduplicated percentile calculations) to reduce latency and computational overhead.

Both projects ingest identical JSON payloads containing latency samples, window size, and requested percentiles. The analyzer returns summary statistics including rolling window aggregates and percentile estimates. Test harnesses benchmark each implementation to quantify improvements.

## Scenario Under Test

- **Capability:** Performance Optimization within Feature & Improvement.
- **Goal:** Reduce analysis latency and resource usage without sacrificing correctness or edge-case handling.
- **Input format:** Python dictionary/JSON object with keys `latencies`, `window_size`, `percentiles` (see `test_data.json`).
- **Output format:** Dictionary containing `overall` statistics, `rolling_window` metrics, and metadata.

## Test Data Coverage

Shared `test_data.json` supplies scenarios mirrored in each project’s `data/` directory:

- Normal workload mixing moderate latencies.
- Edge cases (window equals sample size, window of one).
- Stress scenario with larger monotonic series to spotlight algorithmic complexity.
- Invalid payloads (negative latency, oversized window) to assert defensive validation.

Each entry encodes expected outputs and error types, enabling deterministic validation and performance comparisons.

## Environment Setup

Each project includes a dedicated virtual-environment bootstrapper:

- Baseline: `bash project_a/setup.sh`
- Optimized: `bash project_b/setup_optimized.sh`

Both scripts create `.venv` within the project directory, upgrade `pip`, and install dependencies from `requirements*.txt` (currently `pytest`). Windows virtual environments are detected automatically (`Scripts/activate`).

## Running Tests and Benchmarks

- Baseline only: `bash project_a/run_tests.sh`
- Optimized only: `bash project_b/run_tests.sh`
- Full comparison (runs both suites and regenerates report): `bash run_all.sh`

Each runner executes pytest, measures cumulative/per-call durations, writes structured logs under `logs/`, and records JSON performance summaries in `performance/`. The master script calls `scripts/generate_report.py` to refresh `compare_report.md` with aggregated metrics.

## Outputs and Metrics

- `logs/metrics_*.json` capture accuracy, average runtimes, per-case measurements, and category breakdowns.
- `performance/time_*.txt` stores the same data (JSON) for convenience.
- `compare_report.md` summarizes accuracy, runtime deltas, speedups, and case-by-case comparisons.
- `README.md` (this file) documents setup, test strategy, and limitations.

## Limitations & Notes

- Timing uses `time.perf_counter()` in-process; absolute values vary by hardware, but relative differences remain meaningful.
- Percentile calculation uses the nearest-rank method; ties follow the conventional inclusive strategy.
- Optimizations focus on algorithmic improvements; further speedups (e.g., vectorization, multiprocessing) are possible but outside scope.
- The harness assumes latency lists fit in memory; extremely large datasets may require streaming adaptations.
