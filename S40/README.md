# Performance Optimization Evaluation: Latency Analytics

## 📌 Experiment Summary
- **Scenario:** Optimise an API-latency analytics pipeline that ingests raw response times and computes aggregate metrics for dashboards.
- **Goal:** Demonstrate measurable performance gains while preserving correctness across normal, boundary, invalid, and stress conditions.
- **Projects:**
  - **Project A (baseline):** Inefficient implementation with redundant passes, repeated sorting, and string conversions.
  - **Project B (optimized):** Prefix-sum moving averages, shared sorting, and minimal per-element work.

## 🗂️ Repository Layout
```
.
├── ProjectA/
│   ├── src/original_code.py
│   ├── tests/test_original.py
│   ├── data/test_data.json
│   ├── logs/log_original.txt
│   ├── performance/time_original.txt
│   ├── requirements.txt
│   ├── setup.sh
│   └── run_tests.sh
├── ProjectB/
│   ├── src/optimized_code.py
│   ├── tests/test_optimized.py
│   ├── data/test_data.json
│   ├── logs/log_optimized.txt
│   ├── performance/time_optimized.txt
│   ├── requirements_optimized.txt
│   ├── setup_optimized.sh
│   └── run_tests.sh
├── test_data.json            # Shared canonical test cases
├── compare_report.md         # Before/after analysis (auto-updated by run_all.sh)
├── run_all.sh                # One-click runner for the entire experiment
└── README.md
```

## 🚀 Quick Start
1. **Install dependencies for each project (optional if using `run_all.sh`):**
   ```bash
   cd ProjectA && bash setup.sh
   cd ../ProjectB && bash setup_optimized.sh
   ```
2. **Run the full experiment with one command:**
   ```bash
   bash run_all.sh
   ```
   This script:
   - Executes `ProjectA/run_tests.sh` (baseline pytest suite).
    - Executes `ProjectB/run_tests.sh` (optimized pytest suite).
     - Reads JSON metrics and updates `compare_report.md` with fresh timings and speedups.
3. **Inspect results:**
   - `ProjectA/logs/log_original.txt` & `ProjectB/logs/log_optimized.txt` contain human-readable summaries.
   - `ProjectA/performance/time_original.txt` & `ProjectB/performance/time_optimized.txt` provide machine-readable metrics (JSON).
   - `compare_report.md` summarises correctness coverage and performance deltas.

> ⚙️ **Environment:** Both projects use Python’s standard library only + `pytest`. Virtual environments are managed locally inside each project (`.venv_original`, `.venv_optimized`).

## 🧪 Test Cases
| ID | Type | Focus | Key Checks |
|----|------|-------|------------|
| `normal_small` | Normal | Typical API latency batch | Averages, percentiles, moving-window consistency |
| `edge_sequential` | Edge | Strictly increasing series | Percentile rounding, trailing windows |
| `invalid_value` | Invalid | Non-numeric latency | Robust error handling |
| `boundary_single` | Boundary | Single value + oversized window | Window clamping, threshold ratio |
| `stress_large` | Stress | 2,000-element workload | Throughput, speedup measurement, log generation |

All expected outputs and minimum speedup requirements are recorded in [`test_data.json`](./test_data.json).

## 📊 Metrics & Logs
- **Baseline duration** captured in `ProjectA/performance/time_original.txt` (`{"duration_seconds": ...}`).
- **Optimized summary** in `ProjectB/performance/time_optimized.txt` (`{"baseline_duration": ..., "optimized_duration": ..., "speedup": ...}`).
- **Global comparison** in `compare_report.md`, automatically populated via `run_all.sh`.

## ⚠️ Limitations
- Performance tests rely on CPU-bound workloads; results may vary slightly on different hardware. The required minimum speedups in `test_data.json` include safe margins.
- The optimized implementation focuses on algorithmic improvements. For extreme concurrency scenarios, further work (vectorisation, multiprocessing) could yield additional gains.

## 📚 Further Experiments
- Extend tests with randomized latency distributions and percentile interpolation.
- Integrate asynchronous ingestion benchmarks to gauge end-to-end improvements.
- Add dashboards to visualise latency histograms pre/post optimisation.

Happy testing!
