
# Day 7 — Benchmarking, Containerization and System Integration

## Objective

Measure STALETRACE's performance, containerize the application and verify the complete system across Windows and Linux environments.

## 1. Performance Benchmarking

Implemented a reproducible benchmark suite in `benchmarks/run_benchmarks.py`.

The benchmark measures:

- Custom LRU cache throughput.
- Cache hit rate and eviction statistics.
- Original and minimized trace replay latency.
- Deterministic failure reproduction.
- Delta Debugging latency.
- Failure preservation and one-minimality.

### Benchmark Results

| Metric                                   |                  Result |
| ---------------------------------------- | ----------------------: |
| Cache requests                           |                 100,000 |
| Cache hits                               |                  90,000 |
| Cache misses                             |                  10,000 |
| Cache evictions                          |                   9,360 |
| Cache hit rate                           |                     90% |
| Mean throughput across runs              | 152,928.85 requests/sec |
| Original replay runs                     |                     100 |
| Minimized replay runs                    |                     100 |
| Successful failure reproductions         |                 200/200 |
| Determinism rate within each trace group |                    100% |
| Trace reduction                          |                  42.86% |
| Median replay latency reduction          |                  23.61% |
| Minimization runs                        |                      20 |
| Failure-preserving runs                  |                   20/20 |
| One-minimal runs                         |                   20/20 |
| Mean minimization latency                |             50.40694 ms |

The minimized replay demonstrated improved median latency. Mean and P95 latency were higher in the measured run, including a maximum latency outlier of 20.717 ms.

Detailed results are available in `docs/benchmark-results.md` and `benchmarks/benchmark_results.json`.

## 2. Docker Containerization

Created a Docker application image using:

- Python 3.14 slim Linux base image.
- Pinned Python dependencies.
- Flask application and REST APIs.
- Frontend dashboard.
- Execution trace datasets.
- Regression test generator and runner.
- Automated test suite.
- Performance benchmark scripts.

### Docker Image

| Property                 | Value            |
| ------------------------ | ---------------- |
| Image                    | staletrace:1.0.0 |
| Disk usage               | 333 MB           |
| Content size             | 81.9 MB          |
| Application port         | 5050             |
| Dependencies             | 15               |
| Dependency compatibility | Verified         |

## 3. Dependency Installation Challenge

The initial Docker build encountered intermittent PyPI package retrieval failures.

The issue was resolved using a local wheelhouse containing Linux-compatible Python packages.

All 15 pinned dependencies were downloaded without changing their versions. The image was successfully built using offline pip installation.

Dependency compatibility was verified using `python -m pip check`.

## 4. Docker Compose Integration

Integrated two services:

- `app`: STALETRACE Flask application.
- `mysql`: MySQL 8.4 database.

Implemented:

- Service discovery using the MySQL service name.
- Application and database health checks.
- Health-based startup dependency.
- Local-only published ports.
- Environment-based database credentials.
- Persistent MySQL storage.

### Service Configuration

| Property               | Value                 |
| ---------------------- | --------------------- |
| Application container  | staletrace_app        |
| Database container     | staletrace_mysql      |
| Dashboard              | http://127.0.0.1:5051 |
| Internal database host | mysql                 |
| Internal database port | 3306                  |
| Windows database port  | 3308                  |
| Database               | staletrace_db         |
| Persistent volume      | staletrace_mysql_data |

Both services were verified as healthy.

The application successfully resolved the MySQL service name, authenticated using the configured database user and retrieved the database table list.

## 5. Cross-Platform Automated Testing

| Environment                    | Result     | Execution time |
| ------------------------------ | ---------- | -------------: |
| Windows full test suite        | 115 passed |  16.54 seconds |
| Linux API and frontend suite   | 23 passed  |   6.11 seconds |
| Linux full suite — first run  | 115 passed |  19.65 seconds |
| Linux full suite — second run | 115 passed |  18.13 seconds |

All 115 distinct automated tests passed in both Windows and Linux environments.

## 6. Regression Verification

The generated Python regression test contains 129 lines.

| Implementation    | Actual outcome | Exit code | Expected outcome matched |
| ----------------- | -------------- | --------: | ------------------------ |
| Buggy service     | FAILED         |         1 | Yes                      |
| Corrected service | PASSED         |         0 | Yes                      |

Both Linux regression executions used identical test source, verified through SHA-256 comparison.

## 7. Engineering Decisions

- Used a custom LRU cache to demonstrate data structures and concurrency.
- Used version-based stale-read detection.
- Implemented deterministic replay independently of live thread scheduling.
- Used Delta Debugging to preserve the target failure while reducing trace size.
- Generated executable regression tests from the supported minimized trace pattern.
- Used Docker Compose for reproducible local application and database orchestration.
- Preserved the existing MySQL data volume.
- Used pinned dependencies to reduce environment inconsistency.

## 8. Limitations

- The MVP demonstrates a controlled single-process concurrency scenario rather than a production-scale distributed system.
- Benchmark results represent a synthetic workload on one machine.
- Regression generation supports the implemented stale-read event pattern.
- One-minimality does not guarantee a globally minimum execution trace.
- The Flask development server is intended for trusted local use.
- Application-generated artifacts may be lost when the application container is removed.
- The offline Docker build was verified; the normal online build was blocked by package retrieval issues.
- Automated frontend tests do not replace browser acceptance testing.

## Conclusion

STALETRACE's core implementation, performance benchmarking, Docker application image, Docker Compose orchestration and cross-platform automated testing have been successfully completed.

The project demonstrates automated consistency failure detection, deterministic reproduction, trace minimization and executable regression verification through an interactive developer dashboard.
