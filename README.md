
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
