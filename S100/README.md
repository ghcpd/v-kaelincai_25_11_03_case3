# Evaluation of GPT-5-Codex, GPT-5, Claude Sonnet 4.5, S100, and S40 on Feature & Improvement for Performance Optimisation

## 📌 Overview
This workspace contrasts two implementations of a latency analytics workload that profiles HTTP endpoint performance. **Project A** captures the original, quadratic-time aggregation strategy, while **Project B** introduces a single-pass plus heap-based optimisation. The goal is to quantify improvements in correctness, runtime, scalability, and resilience across a battery of normal, edge, and invalid scenarios.

## 🚀 Performance Optimisation Scenario
- **Objective:** Identify the top-`k` slowest API endpoints by average latency to drive remediation plans.
- **Inputs:** Iterable of request records (`{"endpoint": str, "latency_ms": float}`) supplied as JSON or Python dictionaries. The shared dataset lives in `test_data.json`.
- **Outputs:** Ranked endpoint averages, instrumentation counters (runtime in milliseconds, algorithmic operation counts), and derived performance artefacts written to `logs/` and `performance/` folders.
- **Optimisation Lever:** Replace repeated whole-list scans with a streaming aggregation backed by `heapq.nlargest`, cutting complexity from **O(n²)** to **O(n log k)**.

## 🧪 Test Coverage & Data Generation
| Case | Category | Description | Expected Outcome |
| --- | --- | --- | --- |
| `normal_small` | Functional | Three balanced endpoints with modest traffic. | `/checkout` and `/search` flagged as slowest; deterministic averages. |
| `edge_large_uniform` | Stress | 60 endpoints × 40 requests with patterned jitter. | Highest-index endpoints dominate; verifies scalability. |
| `high_variance` | Edge | Wide latency swings requiring stable averaging. | `/report` remains worst despite outliers; validates numerical stability. |
| `invalid_missing_field` | Invalid | Malformed record lacking `latency_ms`. | Raises `ValueError` in both projects. |
| `invalid_non_iterable` | Invalid | Non-iterable payload. | Raises `ValueError` in both projects. |

`test_data.json` additionally encodes expected averages, operation ceilings, and optimisation targets so the automated tests can assert both correctness and efficiency characteristics.

## 🧰 Repository Layout
```
project_a/        # Baseline implementation (pre-optimisation)
project_b/        # Optimised implementation (post-optimisation)
logs/             # Populated via automation (per-project directories)
performance/      # Populated via automation (per-project directories)
scripts/          # Utility automation including report generation
run_all.sh        # One-click orchestrator (setup → tests → reports)
test_data.json    # Shared structured test cases
compare_report.md # Generated comparison summary (post-run)
README.md         # This document
```

### Project A (Pre-Optimisation)
- Source: `project_a/src/original_code.py`
- Tests: `project_a/tests/test_original.py`
- Performance harness: `project_a/tests/performance_suite.py`
- Artefacts: `project_a/logs/log_original.txt`, `project_a/performance/metrics_original.json`
- Setup: `project_a/setup.sh`, dependencies in `project_a/requirements.txt`

### Project B (Post-Optimisation)
- Source: `project_b/src/optimized_code.py`
- Tests: `project_b/tests/test_optimized.py`
- Performance harness: `project_b/tests/performance_suite.py`
- Artefacts: `project_b/logs/log_optimized.txt`, `project_b/performance/metrics_optimized.json`
- Setup: `project_b/setup_optimized.sh`, dependencies in `project_b/requirements_optimized.txt`

## ⚙️ Environment Setup
1. Ensure **Python 3.10+** is available.
2. For isolated environments, run:
   ```bash
   cd project_a && bash setup.sh
   cd ../project_b && bash setup_optimized.sh
   ```
   Each script provisions a local `.venv` and installs `pytest`.

## ▶️ Running the Automated Workflow
Execute all checks, metrics gathering, and reporting from the repository root:
```bash
bash run_all.sh
```
This performs:
1. Environment provisioning for both projects (idempotent).
2. Unit and property-style tests validating correctness and error handling.
3. Performance harness execution that records per-case runtimes and operation counts.
4. Generation of `compare_report.md` and `comparison_summary.json` via `scripts/generate_comparison.py`.

If your environment lacks `bash`, you can reproduce the steps manually:
```bash
cd project_a
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
pytest tests/test_original.py
python tests/performance_suite.py

cd ../project_b
python -m venv .venv
. .venv/bin/activate
pip install -r requirements_optimized.txt
pytest tests/test_optimized.py
python tests/performance_suite.py

cd ..
python scripts/generate_comparison.py
```

## 📊 Expected Outputs
- **Functional parity:** Both implementations return identical ranked endpoints for valid inputs; invalid inputs raise descriptive errors.
- **Operation reduction:** Optimised operations track near-linear cost (`≤ optimized_operation_ceiling` per case).
- **Runtime improvement:** `compare_report.md` summarises empirical speedups and operation reductions once metrics have been generated.
- **Artefacts:**
  - Logs: `project_a/logs/log_original.txt`, `project_b/logs/log_optimized.txt`
  - Metrics: `project_a/performance/metrics_original.json`, `project_b/performance/metrics_optimized.json`
  - Consolidated summary: `comparison_summary.json`

## ⚠️ Pitfalls & Edge Considerations
- Extremely skewed datasets can still surface identical averages; tie-breaking follows natural order of endpoints.
- Invalid structures (non-iterables, missing keys, negative latencies) raise `ValueError` in both implementations to avoid silent corruption.
- Synthetic stress scenarios purposefully push the baseline algorithm to millions of operations, so avoid massive multipliers when extending tests.

## ❗ Limitations
- The optimisation assumes metrics fit in memory; distributed implementations would require sharding not illustrated here.
- Latency is treated as numeric milliseconds; no percentile summarisation is included.
- Performance harness uses wall-clock timing on the executing host, so absolute runtimes vary, though relative improvements remain consistent.

## 📑 Reference Scripts
- `scripts/generate_comparison.py` — builds `compare_report.md` and `comparison_summary.json`
- `run_all.sh` — orchestrates the full pipeline

## ✅ Next Steps
- Integrate additional anomaly detection metrics (p95, tail latency) for richer comparisons.
- Add optional CSV export for ingestion into BI dashboards.

For questions or extensions, review the individual project README sections or the docstrings within `original_code.py` and `optimized_code.py`.
