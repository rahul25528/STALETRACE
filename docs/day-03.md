
# Day 3 — Event Recording and Deterministic Replay Engine

## Objective

Implement structured execution tracing, persistent trace storage and deterministic failure reproduction using an independent in-memory execution environment.

## Completed Tasks

- Designed a structured event model using dataclasses and StrEnum.
- Implemented a thread-safe event recorder.
- Implemented unique sequential event identifiers.
- Captured nanosecond timestamps.
- Implemented request-level event correlation.
- Instrumented database and cache operations.
- Captured initial application state.
- Recorded 14 actual execution events.
- Implemented JSON trace validation, storage and retrieval.
- Implemented atomic file replacement.
- Developed a deterministic replay engine.
- Reconstructed database, cache and request-local states.
- Independently reproduced the stale-read consistency violation.
- Verified deterministic execution across repeated replays.
- Implemented 23 additional automated tests.

## Event Structure

Each event contains:

- sequence
- timestamp_ns
- request_id
- operation
- product_id
- payload

Sequence numbers define replay order. Timestamps provide diagnostic information.

## Recorded Execution Sequence

| Sequence | Request  | Operation        |
| -------: | -------- | ---------------- |
|        1 | A        | REQUEST_START    |
|        2 | A        | CACHE_MISS       |
|        3 | A        | DB_READ          |
|        4 | B        | REQUEST_START    |
|        5 | B        | DB_UPDATE        |
|        6 | B        | CACHE_INVALIDATE |
|        7 | B        | REQUEST_END      |
|        8 | A        | CACHE_WRITE      |
|        9 | A        | REQUEST_END      |
|       10 | C        | REQUEST_START    |
|       11 | C        | CACHE_HIT        |
|       12 | C        | REQUEST_END      |
|       13 | DETECTOR | DB_READ          |
|       14 | DETECTOR | STALE_READ       |

## Trace Persistence

Execution traces are stored in JSON format.

Example trace:

datasets/traces/stale_read.json

Recorded file size: 7,306 bytes.

Schema version: 1.

Each trace contains the initial state, ordered execution events and original bug report.

The trace store validates structural integrity and preserves original event sequence numbers.

Sequence gaps are intentionally supported to prepare for event minimization.

## Replay Engine

The replay engine reconstructs an independent database and initializes a fresh LRU cache.

It maintains request-local state using composite dictionary keys.

Database updates, cache lookups, cache insertions and invalidations are independently executed in recorded sequence order.

The expected committed version is captured when a fetch request begins.

Diagnostic events and previously recorded bug reports are not used to manufacture replay results.

The existing stale-data detector independently evaluates reconstructed responses.

## Verified Replay Results

| Metric           |   Original |   Replayed |
| ---------------- | ---------: | ---------: |
| Observed Price   | INR 50,000 | INR 50,000 |
| Expected Price   | INR 40,000 | INR 40,000 |
| Observed Version |         91 |         91 |
| Expected Version |         92 |         92 |
| Version Lag      |          1 |          1 |
| Price Difference | INR 10,000 | INR 10,000 |
| Cache Hit Rate   |        50% |        50% |
| Bug Type         | STALE_READ | STALE_READ |

Replay status: BUG_REPRODUCED.

Original and replayed bug reports match exactly.

The reported versions are specific to the saved demonstration trace.

## Automated Testing

| Test Suite     | Passed |
| -------------- | -----: |
| Basic Cache    |      7 |
| LRU Cache      |     11 |
| Concurrency    |      2 |
| Detector       |      6 |
| Integration    |      5 |
| Event Recorder |      7 |
| Trace Capture  |      1 |
| Trace Storage  |      7 |
| Replay Engine  |      8 |
| Total          |     54 |

Full test suite execution time: 10.03 seconds in the verified development run.

The deterministic replay test verifies identical results across 11 executions and confirms that replay does not mutate the input trace.

## Engineering Concepts Covered

- Application instrumentation
- Execution tracing
- Thread-safe event recording
- Dataclasses and enumerations
- Request correlation
- Serialization and deserialization
- Schema versioning
- File persistence
- Atomic file replacement
- State reconstruction
- Deterministic replay
- Request-local state
- Composite dictionary keys
- Custom exceptions
- Counterfactual testing
- Operation dependency validation

## Current Limitations

- Replay models selected application operations rather than arbitrary program instructions.
- Concurrent requests are captured within a controlled single-process environment.
- The current replay engine supports an initially empty cache.
- The replay engine supports the existing product-fetch and price-update workflows.
- Operation dependency validation is limited to the supported workflow.
- The consistency detector focuses on older-version reads.
- Reduced traces may contain unfinished requests. Only completed fetch requests are evaluated for stale-read violations.
- Automatic failure minimization is not yet implemented.

## Next Milestone

Day 4 — Delta Debugging and Automatic Failure Sequence Minimization.

Implement a failure-preserving minimization algorithm that removes unnecessary events while retaining the target stale-read violation.
