# Performance Comparison Report

## Summary
Project A total time: 0.362191 seconds
Project B total time: 0.001996 seconds
Project A throughput: 13.805 tasks/sec
Project B throughput: 2504.759 tasks/sec

## Improvements
{
  "speedup_total_time": 181.458,
  "speedup_throughput": 181.439,
  "avg_latency_reduction_seconds": 0.120064
}

## Detailed Results
### Project A Summary
{
  "total_tasks": 5,
  "successful": 5,
  "failed": 0,
  "avg_latency_seconds": 0.120716,
  "max_latency_seconds": 0.361733,
  "throughput_tasks_per_sec": 13.805,
  "total_time_seconds": 0.362191,
  "mismatches": []
}
### Project B Summary
{
  "total_tasks": 5,
  "successful": 5,
  "failed": 0,
  "avg_latency_seconds": 0.000652,
  "p95_latency_seconds": 0.001389,
  "throughput_tasks_per_sec": 2504.759,
  "total_time_seconds": 0.001996,
  "memory_rss_before": 42848256,
  "memory_rss_after": 43339776,
  "memory_rss_delta": 491520,
  "mismatches": []
}

## Notes
Optimizations include algorithmic improvements, caching, vectorization, and selective parallelism.
Performance numbers are approximate and depend on the execution environment.