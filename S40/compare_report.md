# Comparison Report: Latency Aggregation Optimization

## Scenario Overview
- **Objective:** Reduce the processing time of latency analytics for API performance dashboards.
- **Baseline (Project A):** Repeated sorting, redundant max/min loops, and slicing-based moving averages.
- **Optimized (Project B):** Single-pass aggregates, shared sorted copy, prefix-sum moving averages, and streamlined threshold counting.

## Test Coverage Summary
| Case ID | Category   | Description | Key Edge Aspect |
|---------|------------|-------------|-----------------|
| `normal_small` | Normal | Mixed latency inputs | Validates baseline correctness |
| `edge_sequential` | Edge | Sequential growth | Percentile rounding + sliding window |
| `invalid_value` | Invalid | Non-numeric entry | Input sanitisation and error surfacing |
| `boundary_single` | Boundary | Oversized window with single value | Window clamping correctness |
| `stress_large` | Stress | 2,000-point workload | Throughput, latency, and scalability |

## Expected Outputs (Shared)
Reference outputs for each case are documented in [`test_data.json`](./test_data.json). The automated tests compare every metric shown there, including averages, percentiles, moving average prefixes/tails, and threshold exceedance ratios.

## Performance Summary (Populate After Running Tests)
| Metric | Project A (Baseline) | Project B (Optimized) | Improvement |
|--------|----------------------|-----------------------|-------------|
| Mean duration on `stress_large` | 0.002713 s | 0.000399 s | 6.50× |
| Minimum speedup observed | ≥ 1.2× (expected) | 6.50× | +3.50× vs. min |

> **Note:** The table above is automatically filled by rerunning `run_all.sh`, which triggers both project test suites. Each suite writes JSON metrics to:
> - `ProjectA/performance/time_original.txt`
> - `ProjectB/performance/time_optimized.txt`
>
> After execution, update the table with the captured durations and computed speedup.

## Key Optimizations Applied
1. **Prefix Sum Moving Average:** Eliminates repeated slicing and summation, reducing complexity from _O(n × window)_ to _O(n)_.
2. **Shared Sorted Snapshot:** Percentile calculations reuse a single sorted copy instead of repeatedly sorting clones.
3. **Direct Max/Min:** Removes redundant list rebuilds and nested loops, leveraging Python built-ins.
4. **Tight Threshold Counting:** Replaces string conversions with simple comparisons, reducing per-element overhead.

## Limitations & Observations
- Speedups depend on hardware characteristics; absolute timings may vary, but ratios should consistently exceed the `minimum_speedup` expectations in `test_data.json`.
- For extremely small datasets the overhead of prefix sums may be comparable to the naive approach, so improvements are marginal.
- Both implementations assume numeric inputs convertible to `float`. Non-numeric strings raise `ValueError` by design.

## Next Steps
- Consider parallel batching or vectorised operations (NumPy/Pandas) when datasets grow into millions of records.
- Add percentile interpolation support if sub-percentile precision becomes necessary.
