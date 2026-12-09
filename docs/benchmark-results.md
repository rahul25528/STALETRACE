
# STALETRACE — Performance Benchmark Report

## Benchmark Environment

- Operating system: Windows 11
- Python version: 3.14.3
- Execution model: Single-process local environment
- Measurement tool: Python perf_counter_ns()

## LRU Cache Benchmark

| Metric                      |                  Result |
| --------------------------- | ----------------------: |
| Cache capacity              |                     128 |
| Independent runs            |                      10 |
| Total requests              |                 100,000 |
| Cache hits                  |                  90,000 |
| Cache misses                |                  10,000 |
| Cache evictions             |                   9,360 |
| Cache hit rate              |                     90% |
| Mean throughput across runs | 152,928.85 requests/sec |
| Mean request latency        |             0.007447 ms |

## Deterministic Replay Benchmark

| Metric                   | Original | Minimized |
| ------------------------ | -------: | --------: |
| Events                   |       14 |         8 |
| Runs                     |      100 |       100 |
| Successful reproductions |      100 |       100 |
| Identical results        |      100 |       100 |
| Mean latency (ms)        | 0.263218 |  0.431582 |
| Median latency (ms)      |  0.24315 |   0.18575 |
| P95 latency (ms)         |   0.3559 |    0.3710 |
| Maximum latency (ms)     |   0.6214 |    20.717 |

### Replay Performance Analysis

- Execution trace reduction: 42.86%.
- Median replay latency reduction: 23.61%.
- Median replay speedup: 1.31x.
- Failure reproduction rate: 100%.
- Determinism rate: 100% within each trace's replay group.

The minimized trace demonstrated improved median replay latency. However, its mean and P95 latency were higher in this benchmark run. A maximum latency outlier of 20.717 ms was observed, and its precise cause was not established.

## Delta Debugging Benchmark

| Metric                    |      Result |
| ------------------------- | ----------: |
| Independent runs          |          20 |
| Mean reduction            |      42.86% |
| Mean attempts             |          49 |
| Failure-preserving runs   |       20/20 |
| One-minimal runs          |       20/20 |
| Mean latency              | 50.40694 ms |
| Median latency            |  48.8116 ms |
| P95 latency               |  68.5419 ms |
| Failure preservation rate |        100% |

## Reproduce the Benchmark

Run from the project root:

`python -m benchmarks.run_benchmarks`

The generated report is saved at:

`benchmarks/benchmark_results.json`

## Limitations

- Results represent a controlled synthetic workload on a single machine.
- Cache measurements exclude network and MySQL query latency.
- Replay reliability is measured against the supported recorded stale-read scenario.
- Performance may vary across hardware, operating systems and runtime environments.
- One-minimality does not guarantee global minimum trace size.

## Conclusion

STALETRACE successfully processed 100,000 synthetic cache requests, reproduced the recorded consistency failure across 200 deterministic replay runs and preserved the failure across 20 independent minimization runs.

The results demonstrate repeatable failure reproduction, effective execution trace reduction and automated consistency debugging within the defined MVP scope.
