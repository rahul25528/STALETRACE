
# Day 2 — Race Condition Simulation and Stale-Data Detection

## Objective

Implement controlled concurrent requests, reproduce cache consistency violations and develop an automatic stale-data detection engine.

## Completed Tasks

- Implemented thread-safe LRU cache operations using Python Lock.
- Added automated concurrency tests.
- Implemented database price updates and atomic version increments.
- Implemented transaction commit and rollback.
- Implemented cache invalidation after successful database updates.
- Introduced execution hooks for controlled request scheduling.
- Implemented concurrent request simulation using ThreadPoolExecutor and Event.
- Successfully reproduced a stale cache population race condition.
- Implemented a reusable StaleDataDetector class.
- Generated structured JSON bug reports.
- Implemented end-to-end integration tests.
- Verified database restoration and cache cleanup.

## Race Condition Scenario

1. Customer A requests a product.
2. The cache misses, and Customer A retrieves the current database record.
3. Customer A pauses before inserting the record into the cache.
4. Administrator B updates the product price and increments its version.
5. Administrator B invalidates the cached product.
6. Customer A resumes and inserts the outdated product record.
7. Customer C requests the product and receives stale information.
8. STALETRACE compares the observed version against the expected committed version and detects the violation.

## Verified Bug Report

| Parameter           | Value      |
| ------------------- | ---------- |
| Bug Type            | STALE_READ |
| Product             | Smartphone |
| Observed Price      | INR 50,000 |
| Expected Price      | INR 40,000 |
| Observed Version    | 11         |
| Expected Version    | 12         |
| Version Lag         | 1          |
| Price Difference    | INR 10,000 |
| Price Overstatement | 25%        |
| Detection Status    | DETECTED   |

The version numbers represent one verified simulation run and increase during subsequent executions.

## Synchronization Mechanisms

### Lock

Protects individual LRU cache operations and shared internal data structures from concurrent modification.

### Event

Coordinates execution between reader and writer threads to reproduce the race condition without relying on arbitrary sleep durations.

### ThreadPoolExecutor

Manages concurrent request execution and propagates worker exceptions through Future objects.

## Detection Algorithm

The detector compares records belonging to the same product.

A stale-read violation is reported when the observed version is lower than the expected committed version.

The detector returns a structured dictionary containing product information, observed and expected values, version lag, price discrepancy and the violated consistency rule.

The expected version must represent the appropriate committed state for the request.

## Automated Testing Results

| Test Suite          | Passed | Failed |
| ------------------- | -----: | -----: |
| Basic Cache         |      7 |      0 |
| LRU Cache           |     11 |      0 |
| Concurrency         |      2 |      0 |
| Stale-Data Detector |      6 |      0 |
| Integration         |      5 |      0 |
| Total               |     31 |      0 |

Full test suite execution time: 3.17 seconds in the recorded run.

Integration-only execution time: 8.12 seconds in a separate recorded run.

## Engineering Concepts Covered

- Multithreading
- Race conditions
- Mutual exclusion
- Thread synchronization
- Controlled execution scheduling
- Cache consistency
- Cache invalidation
- Database transactions
- Atomic version increments
- Callback hooks
- Structured JSON reporting
- Unit testing
- Integration testing
- Pytest fixtures
- Exception handling
- Resource cleanup

## Current Limitations

- Concurrent requests are simulated within a single Python process.
- The LRU cache is thread-safe, but the cache-aside workflow intentionally retains a consistency weakness.
- The detector currently focuses on older-version reads.
- Integration tests use the local development database and require isolated execution.
- Event recording, automatic replay and failure minimization have not yet been implemented.

## Next Milestone

Day 3 — Event Recording and Deterministic Replay Engine.

Implement structured event capture, execution trace persistence and deterministic reproduction of recorded failure sequences.
