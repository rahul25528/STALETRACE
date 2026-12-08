
# STALETRACE

### Cache Consistency Bug Detection, Deterministic Replay and Regression Testing Engine

STALETRACE is a developer-focused software engineering project designed to detect, reproduce, minimize and prevent cache consistency bugs in simulated distributed applications.

## Problem Statement

Modern applications use caching to improve performance and reduce database load. However, concurrent requests and incorrect cache invalidation can cause applications to serve outdated information.

These bugs are often difficult to reproduce because they depend on the order and timing of operations.

STALETRACE aims to address this problem through event recording, deterministic replay, failure minimization and automated regression test generation.

## Project Objectives

- Detect stale-data and cache consistency violations.
- Simulate concurrency-related cache failures.
- Record application operations and execution order.
- Reproduce failures through deterministic replay.
- Minimize failure-inducing event sequences using Delta Debugging.
- Automatically generate executable Pytest regression tests.
- Provide a web-based visualization dashboard.

## Technology Stack

| Component            | Technology                           |
| -------------------- | ------------------------------------ |
| Programming Language | Python                               |
| Backend Framework    | Flask (planned)                      |
| Database             | MySQL 8.4                            |
| Frontend             | HTML, CSS, JavaScript (planned)      |
| Containerization     | Docker and Docker Compose            |
| Testing              | Pytest                               |
| Version Control      | Git and GitHub                       |
| Data Structures      | HashMap, Doubly Linked List          |
| Algorithms           | LRU Cache, Delta Debugging (planned) |

## Implemented Features

- Docker-based MySQL database.
- Environment-based database configuration.
- Python–MySQL integration.
- Custom in-memory cache.
- Cache-Aside design pattern.
- Custom LRU cache using HashMap and Doubly Linked List.
- Cache hit, miss and eviction statistics.
- Independent copies of cached data.
- 18 automated unit tests.

## Project Structure

```text
STALETRACE/
├── backend/
│   ├── __init__.py
│   ├── db.py
│   ├── cache.py
│   ├── lru_cache.py
│   └── product_service.py
├── benchmarks/
├── database/
│   └── init.sql
├── datasets/
├── docs/
├── frontend/
├── generated_tests/
├── tests/
│   ├── test_cache.py
│   └── test_lru_cache.py
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Local Setup

### Prerequisites

- Python
- Docker Desktop
- Docker Compose
- Git

### Configure the Environment

Create a `.env` file using `.env.example` as a template. Configure strong local database passwords.

### Start MySQL

```bash
docker compose up -d
```

### Create a Virtual Environment

```powershell
python -m venv .venv
```

### Install Dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Test Database Connectivity

```powershell
.\.venv\Scripts\python.exe -m backend.db
```

### Run the LRU Cache Demonstration

```powershell
.\.venv\Scripts\python.exe -m backend.product_service
```

### Execute Automated Tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v
```

## Testing Status

| Test Suite  | Passed | Failed |
| ----------- | -----: | -----: |
| Basic Cache |      7 |      0 |
| LRU Cache   |     11 |      0 |
| Total       |     18 |      0 |

## Development Roadmap

- [X] Day 1 — Project foundation, database, cache engine and unit testing
- [ ] Day 2 — Race condition simulation and stale-data detection
- [ ] Day 3 — Event recording and deterministic replay
- [ ] Day 4 — Delta Debugging and event sequence minimization
- [ ] Day 5 — Regression test generation and REST APIs
- [ ] Day 6 — Frontend visualization dashboard
- [ ] Day 7 — Testing, benchmarking, Docker deployment and documentation

## Current Limitations

The current implementation uses local, in-memory caches and is not yet thread-safe. Distributed execution, automatic bug detection, deterministic replay and regression test generation are planned features.

## Project Status

Under active development.

## Author

Rahul S.
