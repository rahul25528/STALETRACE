# STALETRACE

**Cache Consistency Bug Detection, Deterministic Replay and Regression Testing Engine**

![Python](https://img.shields.io/badge/Python-3.14-blue)
![MySQL](https://img.shields.io/badge/MySQL-8.4-orange)
![Docker](https://img.shields.io/badge/Docker-Enabled-blue)
![Tests](<https://img.shields.io/badge/Tests-54%20Passed-brightgreen>)
![Status](<https://img.shields.io/badge/Status-In%20Development-yellow>)

## Overview

STALETRACE is a developer-focused debugging engine designed to detect, reproduce, minimize and prevent cache consistency failures in simulated distributed application workflows.

It combines controlled concurrency, custom caching algorithms, version-based consistency checking, execution tracing and deterministic replay.

## Problem Statement

Modern applications use caching to improve performance and reduce database load. However, concurrent operations can introduce cache consistency failures in which outdated information is returned after a database update.

Such failures are difficult to reproduce because they depend on execution ordering.

STALETRACE captures these operations and reconstructs the failure in a deterministic execution environment.

## System Architecture

```mermaid
flowchart TD
    A[Concurrent Application Requests] --> B[Product Service]
    B --> C[Thread-Safe LRU Cache]
    B --> D[MySQL Database]
    B --> E[Event Recorder]
    C --> F[Consistency Detector]
    D --> F
    F --> G[Structured Bug Report]
    E --> H[JSON Trace Store]
    G --> H
    H --> I[Deterministic Replay Engine]
    I --> J[Reconstructed Database and Cache]
    J --> K[Independent Consistency Evaluation]
    K -.-> L[Delta Debugging - Planned]
    L -.-> M[Regression Test Generator - Planned]
    M -.-> N[Visualization Dashboard - Planned]
```

## Implemented Features

### Cache and Database Infrastructure

- Custom HashMap-based cache.
- Custom LRU cache using HashMap and Doubly Linked List.
- Thread-safe cache operations.
- Cache hit, miss and eviction metrics.
- Docker-based MySQL infrastructure.
- Parameterized SQL queries.
- Atomic database version increments.
- Transaction commit and rollback.
- Cache invalidation.

### Bug Detection

- Controlled concurrent request simulation.
- Deterministic scheduling using threading events.
- Stale cache population race condition reproduction.
- Version-based stale-read detection.
- Structured JSON bug reports.
- Automatic sample-data restoration.

### Execution Tracing

- Structured event model.
- Thread-safe event recorder.
- Sequential event identifiers.
- Nanosecond timestamps.
- Request-level event correlation.
- Automatic database and cache operation instrumentation.
- Initial-state capture.
- JSON trace persistence.
- Trace schema validation.
- Atomic file replacement.

### Deterministic Replay

- Independent in-memory database reconstruction.
- Fresh LRU cache for each replay.
- Request-local state reconstruction.
- Ordered operation execution.
- Independent consistency evaluation.
- Repeated deterministic failure reproduction.
- Operation dependency validation.
- Counterfactual event-removal testing.

## Demonstrated Failure

A customer reads the original product record before an administrator updates the database.

The administrator completes the update and cache invalidation.

The original customer request subsequently inserts its outdated product record into the cache.

A later customer receives the stale cached value.

STALETRACE detects, records and independently reproduces this consistency violation.

## Verified Results

| Metric           | Original Execution |     Replay |
| ---------------- | -----------------: | ---------: |
| Observed Price   |         INR 50,000 | INR 50,000 |
| Expected Price   |         INR 40,000 | INR 40,000 |
| Observed Version |                 91 |         91 |
| Expected Version |                 92 |         92 |
| Version Lag      |                  1 |          1 |
| Price Difference |         INR 10,000 | INR 10,000 |
| Cache Hit Rate   |                50% |        50% |

- Recorded events: 14
- Trace schema version: 1
- Example trace size: 7,306 bytes
- Bug type: STALE_READ
- Replay status: BUG_REPRODUCED
- Original and replayed bug reports match exactly.

These results represent a verified demonstration trace.

## Technology Stack

| Component            | Technology                       |
| -------------------- | -------------------------------- |
| Programming Language | Python                           |
| Database             | MySQL 8.4                        |
| Containerization     | Docker, Docker Compose           |
| Concurrency          | Threading, ThreadPoolExecutor    |
| Testing              | Pytest                           |
| Data Structures      | HashMap, Doubly Linked List      |
| Algorithms           | LRU Cache                        |
| Trace Storage        | JSON                             |
| Replay               | In-memory state reconstruction   |
| Backend API          | Flask — Planned                 |
| Frontend             | HTML, CSS, JavaScript — Planned |
| Failure Minimization | Delta Debugging — Planned       |

## Project Structure

```text
STALETRACE/
├── backend/
│   ├── __init__.py
│   ├── db.py
│   ├── cache.py
│   ├── lru_cache.py
│   ├── product_service.py
│   ├── update_demo.py
│   ├── race_simulator.py
│   ├── detector.py
│   ├── event.py
│   ├── recorder.py
│   ├── trace_store.py
│   └── replay_engine.py
├── database/
│   └── init.sql
├── datasets/
│   └── traces/
│       └── stale_read.json
├── tests/
│   ├── test_cache.py
│   ├── test_lru_cache.py
│   ├── test_concurrency.py
│   ├── test_detector.py
│   ├── test_integration.py
│   ├── test_recorder.py
│   ├── test_trace_capture.py
│   ├── test_trace_store.py
│   └── test_replay.py
├── docs/
│   ├── day-01.md
│   ├── day-02.md
│   └── day-03.md
├── benchmarks/
├── frontend/
├── generated_tests/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Installation and Setup

### Clone Repository

```powershell
git clone https://github.com/rahul25528/STALETRACE.git
cd STALETRACE
```

### Configure Environment

```powershell
Copy-Item .env.example .env
```

Replace example passwords with local development credentials.

### Start Database

```powershell
docker compose up -d
```

### Create Python Environment

```powershell
python -m venv .venv
```

### Install Dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Usage

### Verify Database Connectivity

```powershell
.\.venv\Scripts\python.exe -m backend.db
```

### Run LRU Cache Demonstration

```powershell
.\.venv\Scripts\python.exe -m backend.product_service
```

### Run Cache Invalidation Demonstration

```powershell
.\.venv\Scripts\python.exe -m backend.update_demo
```

### Reproduce and Detect a Race Condition

```powershell
.\.venv\Scripts\python.exe -m backend.race_simulator
```

### Capture and Save an Execution Trace

```powershell
.\.venv\Scripts\python.exe -m backend.trace_store
```

The command creates or replaces datasets/traces/stale_read.json.

### Execute Deterministic Replay

```powershell
.\.venv\Scripts\python.exe -m backend.replay_engine
```

The replay engine reconstructs application state from the saved trace without connecting to live MySQL.

### Execute Replay Tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_replay.py -v
```

### Execute All Automated Tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v
```

MySQL must be running for the full integration test suite. Use the isolated development database because capture operations modify sample product data before restoring the original price.

## Automated Testing Results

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

All 54 automated tests passed in the recorded development run.

## Development Roadmap

- [X] Day 1 — Project foundation, database and custom LRU cache
- [X] Day 2 — Race condition simulation and stale-data detection
- [X] Day 3 — Event recording and deterministic replay
- [ ] Day 4 — Delta Debugging and event minimization
- [ ] Day 5 — Automatic regression test generation and REST APIs
- [ ] Day 6 — Frontend visualization dashboard
- [ ] Day 7 — Benchmarking, deployment and final documentation

## Current Limitations

The current implementation uses controlled concurrent requests within a single Python process.

Replay reconstructs supported application operations rather than arbitrary machine instructions or production-system execution.

The initial cache must be empty. The existing replay model supports product-fetch and price-update workflows.

The cache consistency weakness is intentionally preserved for debugging and testing purposes.

Automatic failure minimization and regression test generation remain planned features.

## Author

Rahul S.

## Project Status

Under active developmen

# STALETRACE

**Cache Consistency Bug Detection, Deterministic Replay and Regression Testing Engine**

![Python](https://img.shields.io/badge/Python-3.14-blue)
![MySQL](https://img.shields.io/badge/MySQL-8.4-orange)
![Docker](https://img.shields.io/badge/Docker-Enabled-blue)
![Tests](<https://img.shields.io/badge/Tests-31%20Passed-brightgreen>)
![Status](<https://img.shields.io/badge/Status-In%20Development-yellow>)

## Overview

STALETRACE is a developer-focused debugging engine designed to detect, reproduce, minimize and prevent cache consistency bugs in simulated distributed application workflows.

The project investigates concurrency-related stale-data failures using controlled execution scheduling, version tracking, structured bug reporting and automated testing.

## Problem Statement

Modern software applications use caching to reduce database load and improve response times. However, concurrent requests and incorrect cache synchronization can cause outdated information to be served.

These failures can be difficult to reproduce because they depend on execution ordering.

STALETRACE aims to make such failures detectable, reproducible and easier to debug.

## Architecture

```mermaid
flowchart TD
    A[Concurrent Requests] --> B[Product Service]
    B --> C[Thread-Safe LRU Cache]
    B --> D[MySQL Database]
    C --> E[Observed Product State]
    D --> F[Expected Product State]
    E --> G[Stale-Data Detector]
    F --> G
    G --> H[Structured JSON Bug Report]
    H -.-> I[Event Recording and Replay - Planned]
    I -.-> J[Delta Debugging - Planned]
    J -.-> K[Regression Test Generation - Planned]
```

## Implemented Features

- Docker-based MySQL infrastructure.
- Environment-based database configuration.
- Parameterized SQL queries.
- Custom HashMap-based cache.
- Custom LRU cache using HashMap and Doubly Linked List.
- Thread-safe cache operations.
- Cache-Aside design pattern.
- Cache hit, miss and eviction metrics.
- Atomic database version increments.
- Cache invalidation.
- Controlled concurrent request simulation.
- Reproducible stale cache population race condition.
- Automatic stale-data detection.
- Structured JSON bug reports.
- Automated database restoration.
- 31 automated unit, concurrency and integration tests.

## Demonstrated Bug

A customer reads the original smartphone price before an administrator updates the database.

The administrator completes the update and cache invalidation.

The original customer request subsequently inserts outdated information into the cache.

A later customer receives the outdated price.

### Detection Results

| Metric           | Result     |
| ---------------- | ---------- |
| Observed Price   | INR 50,000 |
| Expected Price   | INR 40,000 |
| Observed Version | 11         |
| Expected Version | 12         |
| Version Lag      | 1          |
| Price Difference | INR 10,000 |
| Bug Type         | STALE_READ |

These values represent a verified simulation run.

## Technology Stack

| Component            | Technology                       |
| -------------------- | -------------------------------- |
| Programming Language | Python                           |
| Database             | MySQL 8.4                        |
| Containerization     | Docker, Docker Compose           |
| Concurrency          | Threading, ThreadPoolExecutor    |
| Testing              | Pytest                           |
| Data Structures      | HashMap, Doubly Linked List      |
| Algorithms           | LRU Cache                        |
| Backend API          | Flask — Planned                 |
| Frontend             | HTML, CSS, JavaScript — Planned |
| Failure Minimization | Delta Debugging — Planned       |

## Project Structure

```text
STALETRACE/
├── backend/
│   ├── __init__.py
│   ├── db.py
│   ├── cache.py
│   ├── lru_cache.py
│   ├── product_service.py
│   ├── update_demo.py
│   ├── race_simulator.py
│   └── detector.py
├── database/
│   └── init.sql
├── tests/
│   ├── test_cache.py
│   ├── test_lru_cache.py
│   ├── test_concurrency.py
│   ├── test_detector.py
│   └── test_integration.py
├── docs/
│   ├── day-01.md
│   └── day-02.md
├── benchmarks/
├── datasets/
├── frontend/
├── generated_tests/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Installation and Setup

### Clone Repository

```powershell
git clone https://github.com/rahul25528/STALETRACE.git
cd STALETRACE
```

### Configure Environment

```powershell
Copy-Item .env.example .env
```

Replace the example passwords with your own local development credentials.

### Start Database

```powershell
docker compose up -d
```

### Create Python Environment

```powershell
python -m venv .venv
```

### Install Dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Verify Database Connectivity

```powershell
.\.venv\Scripts\python.exe -m backend.db
```

### Run LRU Demonstration

```powershell
.\.venv\Scripts\python.exe -m backend.product_service
```

### Run Cache Invalidation Demonstration

```powershell
.\.venv\Scripts\python.exe -m backend.update_demo
```

### Reproduce and Detect a Race Condition

```powershell
.\.venv\Scripts\python.exe -m backend.race_simulator
```

### Execute Automated Tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v
```

MySQL must be running for integration tests. Use the isolated development database, as simulations modify sample product data before restoring the original price.

## Testing Results

| Test Suite  | Passed |
| ----------- | -----: |
| Basic Cache |      7 |
| LRU Cache   |     11 |
| Concurrency |      2 |
| Detector    |      6 |
| Integration |      5 |
| Total       |     31 |

All 31 tests passed in the recorded development run.

## Development Roadmap

- [X] Day 1 — Project foundation, database and custom LRU cache
- [X] Day 2 — Race condition simulation and automatic stale-data detection
- [ ] Day 3 — Event recording and deterministic replay
- [ ] Day 4 — Delta Debugging and event minimization
- [ ] Day 5 — Automatic regression test generation and REST APIs
- [ ] Day 6 — Frontend visualization dashboard
- [ ] Day 7 — Benchmarking, deployment and final documentation

## Current Limitations

The current implementation simulates concurrent requests within one Python process. The cache-aside consistency weakness is intentionally preserved for debugging purposes.

Event recording, deterministic replay, failure minimization and regression test generation remain planned features.

## Author

Rahul S.

## Project Status

Under active development.

# STALETRACE

**Cache Consistency Bug Detection, Deterministic Replay and Regression Testing Engine**

![Python](https://img.shields.io/badge/Python-3.14-blue)
![MySQL](https://img.shields.io/badge/MySQL-8.4-orange)
![Docker](https://img.shields.io/badge/Docker-Enabled-blue)
![Tests](<https://img.shields.io/badge/Tests-31%20Passed-brightgreen>)
![Status](<https://img.shields.io/badge/Status-In%20Development-yellow>)

## Overview

STALETRACE is a developer-focused debugging engine designed to detect, reproduce, minimize and prevent cache consistency bugs in simulated distributed application workflows.

The project investigates concurrency-related stale-data failures using controlled execution scheduling, version tracking, structured bug reporting and automated testing.

## Problem Statement

Modern software applications use caching to reduce database load and improve response times. However, concurrent requests and incorrect cache synchronization can cause outdated information to be served.

These failures can be difficult to reproduce because they depend on execution ordering.

STALETRACE aims to make such failures detectable, reproducible and easier to debug.

## Architecture

```mermaid
flowchart TD
    A[Concurrent Requests] --> B[Product Service]
    B --> C[Thread-Safe LRU Cache]
    B --> D[MySQL Database]
    C --> E[Observed Product State]
    D --> F[Expected Product State]
    E --> G[Stale-Data Detector]
    F --> G
    G --> H[Structured JSON Bug Report]
    H -.-> I[Event Recording and Replay - Planned]
    I -.-> J[Delta Debugging - Planned]
    J -.-> K[Regression Test Generation - Planned]
```

## Implemented Features

- Docker-based MySQL infrastructure.
- Environment-based database configuration.
- Parameterized SQL queries.
- Custom HashMap-based cache.
- Custom LRU cache using HashMap and Doubly Linked List.
- Thread-safe cache operations.
- Cache-Aside design pattern.
- Cache hit, miss and eviction metrics.
- Atomic database version increments.
- Cache invalidation.
- Controlled concurrent request simulation.
- Reproducible stale cache population race condition.
- Automatic stale-data detection.
- Structured JSON bug reports.
- Automated database restoration.
- 31 automated unit, concurrency and integration tests.

## Demonstrated Bug

A customer reads the original smartphone price before an administrator updates the database.

The administrator completes the update and cache invalidation.

The original customer request subsequently inserts outdated information into the cache.

A later customer receives the outdated price.

### Detection Results

| Metric           | Result     |
| ---------------- | ---------- |
| Observed Price   | INR 50,000 |
| Expected Price   | INR 40,000 |
| Observed Version | 11         |
| Expected Version | 12         |
| Version Lag      | 1          |
| Price Difference | INR 10,000 |
| Bug Type         | STALE_READ |

These values represent a verified simulation run.

## Technology Stack

| Component            | Technology                       |
| -------------------- | -------------------------------- |
| Programming Language | Python                           |
| Database             | MySQL 8.4                        |
| Containerization     | Docker, Docker Compose           |
| Concurrency          | Threading, ThreadPoolExecutor    |
| Testing              | Pytest                           |
| Data Structures      | HashMap, Doubly Linked List      |
| Algorithms           | LRU Cache                        |
| Backend API          | Flask — Planned                 |
| Frontend             | HTML, CSS, JavaScript — Planned |
| Failure Minimization | Delta Debugging — Planned       |

## Project Structure

```text
STALETRACE/
├── backend/
│   ├── __init__.py
│   ├── db.py
│   ├── cache.py
│   ├── lru_cache.py
│   ├── product_service.py
│   ├── update_demo.py
│   ├── race_simulator.py
│   └── detector.py
├── database/
│   └── init.sql
├── tests/
│   ├── test_cache.py
│   ├── test_lru_cache.py
│   ├── test_concurrency.py
│   ├── test_detector.py
│   └── test_integration.py
├── docs/
│   ├── day-01.md
│   └── day-02.md
├── benchmarks/
├── datasets/
├── frontend/
├── generated_tests/
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Installation and Setup

### Clone Repository

```powershell
git clone https://github.com/rahul25528/STALETRACE.git
cd STALETRACE
```

### Configure Environment

```powershell
Copy-Item .env.example .env
```

Replace the example passwords with your own local development credentials.

### Start Database

```powershell
docker compose up -d
```

### Create Python Environment

```powershell
python -m venv .venv
```

### Install Dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Verify Database Connectivity

```powershell
.\.venv\Scripts\python.exe -m backend.db
```

### Run LRU Demonstration

```powershell
.\.venv\Scripts\python.exe -m backend.product_service
```

### Run Cache Invalidation Demonstration

```powershell
.\.venv\Scripts\python.exe -m backend.update_demo
```

### Reproduce and Detect a Race Condition

```powershell
.\.venv\Scripts\python.exe -m backend.race_simulator
```

### Execute Automated Tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v
```

MySQL must be running for integration tests. Use the isolated development database, as simulations modify sample product data before restoring the original price.

## Testing Results

| Test Suite  | Passed |
| ----------- | -----: |
| Basic Cache |      7 |
| LRU Cache   |     11 |
| Concurrency |      2 |
| Detector    |      6 |
| Integration |      5 |
| Total       |     31 |

All 31 tests passed in the recorded development run.

## Development Roadmap

- [X] Day 1 — Project foundation, database and custom LRU cache
- [X] Day 2 — Race condition simulation and automatic stale-data detection
- [ ] Day 3 — Event recording and deterministic replay
- [ ] Day 4 — Delta Debugging and event minimization
- [ ] Day 5 — Automatic regression test generation and REST APIs
- [ ] Day 6 — Frontend visualization dashboard
- [ ] Day 7 — Benchmarking, deployment and final documentation

## Current Limitations

The current implementation simulates concurrent requests within one Python process. The cache-aside consistency weakness is intentionally preserved for debugging purposes.

Event recording, deterministic replay, failure minimization and regression test generation remain planned features.

## Author

Rahul S.

## Project Status

Under active development.

## Delta Debugging and Trace Minimization

STALETRACE implements a DDMin-based execution trace minimization engine that automatically removes unnecessary operations while preserving the original cache consistency failure.

### Features

- Automated failure-preserving trace reduction
- PASS, FAIL, and UNRESOLVED outcome classification
- One-minimality verification
- Deterministic failure reproduction
- Structured JSON minimization reports
- Original trace preservation

### Initial Experimental Results

| Metric                     |     Result |
| -------------------------- | ---------: |
| Original execution events  |         14 |
| Minimized execution events |          8 |
| Trace reduction            |     42.86% |
| File size reduction        |     39.09% |
| Sample minimization time   |  14.924 ms |
| Failure preservation       | Successful |
| Automated tests passed     |      80/80 |

### Run the Trace Minimizer

```bash
python -m backend.minimizer
```

### Run Automated Tests

```bash
python -m pytest tests -q
```

The minimized execution trace preserves the original stale-read failure and serves as input for automatic regression test generation.

## Automatic Regression Test Generation

STALETRACE automatically converts minimized cache consistency failure traces into executable Pytest regression tests.

### Capabilities

- Deterministic Python test generation
- Automatic stale-read failure verification
- Generation-based cache consistency correction
- Buggy and corrected implementation comparison
- SHA-256 source integrity verification
- Isolated regression test execution

### Verified Results

| Metric                     | Result                   |
| -------------------------- | ------------------------ |
| Original execution events  | 14                       |
| Minimized execution events | 8                        |
| Trace reduction            | 42.86%                   |
| Generated Python code      | 129 lines                |
| Buggy implementation       | Test failed as expected  |
| Corrected implementation   | Test passed              |
| Generated test integrity   | Identical SHA-256 hashes |
| Automated tests            | 110/110 passed           |

### Generate a Regression Test

```bash
python -m backend.test_generator
```

### REST API

Start the local Flask server:

```bash
python -m backend.app
```

Server address: http://127.0.0.1:5050

| Method | Endpoint                  |
| ------ | ------------------------- |
| GET    | /api/health               |
| GET    | /api/traces               |
| GET    | /api/traces/original      |
| GET    | /api/traces/minimized     |
| POST   | /api/replay/original      |
| POST   | /api/replay/minimized     |
| POST   | /api/minimize             |
| POST   | /api/generate-test        |
| GET    | /api/generated-test       |
| POST   | /api/run-regression/buggy |
| POST   | /api/run-regression/fixed |

### Run the Automated Test Suite

```bash
python -m pytest tests -q
```

The regular automated test suite verifies both expected regression failure and successful correction. The separately generated regression test intentionally fails when executed against the buggy implementation.

The current MVP supports a controlled cache consistency failure scenario and is intended for trusted local development.

## Interactive Debugging Dashboard

STALETRACE provides a developer-facing web interface built using HTML, CSS and vanilla JavaScript, integrated with Flask REST APIs.

### Dashboard Features

- Live backend health monitoring
- Execution trace visualization
- Expandable JSON event payloads
- Deterministic failure replay
- Stale-read consistency reports
- Interactive Delta Debugging
- Side-by-side trace comparison
- Automatically generated Python regression tests
- Python source viewer and export controls
- Buggy versus corrected service verification
- SHA-256 test integrity verification
- Pytest execution logs
- Responsive dark-themed interface

### Launch the Dashboard

From the project root, execute:

```bash
python -m backend.app
```

Open http://127.0.0.1:5050 in your browser.

### Debugging Workflow

1. Inspect the original execution trace.
2. Replay the recorded failure.
3. Examine the consistency violation.
4. Execute Delta Debugging.
5. Compare original and minimized execution traces.
6. Generate an executable regression test.
7. Run the test against buggy and corrected implementations.
8. Verify identical SHA-256 hashes and expected test outcomes.

### Verified Results

| Metric                | Result            |
| --------------------- | ----------------- |
| Execution events      | 14 reduced to 8   |
| Trace reduction       | 42.86%            |
| Failure preservation  | Verified          |
| One-minimality        | Verified          |
| Generated Python code | 129 lines         |
| Buggy service         | FAILED (expected) |
| Corrected service     | PASSED            |
| Automated tests       | 115/115 passed    |

### Validate the Frontend

```bash
node --check frontend/app.js
python -m pytest tests/test_frontend.py -v
```

### Run All Automated Tests

```bash
python -m pytest tests -q
```

The current MVP demonstrates cache consistency debugging through a controlled concurrent execution scenario, deterministic replay and automated regression verification.

## Performance Benchmarks

STALETRACE includes a reproducible benchmark suite for cache operations, deterministic replay and failure-preserving trace minimization.

| Metric                              |         Measured result |
| ----------------------------------- | ----------------------: |
| Synthetic cache requests            |                 100,000 |
| Cache hit rate                      |                     90% |
| Mean cache throughput across runs   | 152,928.85 requests/sec |
| Deterministic failure reproductions |                 200/200 |
| Original execution events           |                      14 |
| Minimized execution events          |                       8 |
| Trace reduction                     |                  42.86% |
| Median replay speedup               |                   1.31x |
| Median replay latency reduction     |                  23.61% |
| Failure-preserving minimizations    |                   20/20 |
| One-minimality verification         |                   20/20 |
| Mean minimization latency           |               50.407 ms |
| Automated tests                     |                 115/115 |

These measurements represent a controlled synthetic workload on one machine. The minimized trace improved median replay latency, but mean and P95 latency increased in the measured run.

Run the benchmarks:

`python -m benchmarks.run_benchmarks`

See [Benchmark Report](docs/benchmark-results.md) for the complete analysis.

## Run with Docker Compose

### Prerequisites

- Docker Desktop or Docker Engine.
- Docker Compose.
- A configured `.env` file containing the required database settings.

### Build and Start

`docker compose up --build -d`

Open http://127.0.0.1:5051.

For an existing locally built application image, use:

`docker compose up -d --no-build --pull never`

Check service status:

`docker compose ps`

Run the complete automated test suite:

`docker compose exec app python -m pytest tests -q`

Stop the services:

`docker compose stop`

The MySQL database uses a persistent named volume.

### Docker Build Troubleshooting

If dependency downloads fail because of PyPI connectivity issues, download compatible Linux wheels into a local `wheelhouse` directory and build using the offline Dockerfile.

`docker build --network=none -f Dockerfile.offline -t staletrace:1.0.0 .`

The offline build and subsequent Docker Compose integration were verified successfully.

## Cross-Platform Testing

| Environment                         | Result           |
| ----------------------------------- | ---------------- |
| Windows                             | 115/115 passed   |
| Linux Docker container              | 115/115 passed   |
| Docker Compose with MySQL           | Verified         |
| Buggy regression implementation     | Expected failure |
| Corrected regression implementation | Passed           |

## Project Documentation

- [System Architecture](docs/architecture.md)
- [Performance Benchmarks](docs/benchmark-results.md)
- [Day 6 — Interactive Dashboard](docs/day-06.md)
- [Day 7 — Containerization and Integration](docs/day-07.md)

## Project Status

STALETRACE v1.0.0 implements a complete local MVP for detecting, reproducing, minimizing and automatically generating regression tests for the supported cache consistency failure scenario.

The application is intended for trusted local development and software engineering demonstrations, not public production deployment.

## Application Screenshots

### Dashboard Overview

![Dashboard](docs/screenshots/dashboard.png)

### Execution Timeline

![Execution Timeline](docs/screenshots/execution-timeline.png)

### Consistency Bug Detection

![Bug Report](docs/screenshots/bug-report.png)

### Delta Debugging and Trace Minimization

![Trace Minimization](docs/screenshots/trace-minimization.png)

### Automated Regression Lab

![Regression Lab](docs/screenshots/regression-lab.png)
