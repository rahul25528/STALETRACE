# STALETRACE — System Architecture

## Overview

STALETRACE is a developer-oriented debugging platform for reproducing and minimizing cache consistency failures and converting them into executable regression tests.

## Technology Stack

| Layer                | Technology                |
| -------------------- | ------------------------- |
| Programming language | Python                    |
| Backend framework    | Flask                     |
| Database             | MySQL 8.4                 |
| Cache                | Custom thread-safe LRU    |
| Frontend             | HTML, CSS, JavaScript     |
| Testing              | Pytest                    |
| Containerization     | Docker and Docker Compose |
| Version control      | Git and GitHub            |

## Core Modules

| Module                           | Responsibility                           |
| -------------------------------- | ---------------------------------------- |
| backend/db.py                    | Database connectivity and operations     |
| backend/cache.py                 | Basic cache operations                   |
| backend/lru_cache.py             | Thread-safe LRU cache                    |
| backend/product_service.py       | Intentionally buggy product service      |
| backend/fixed_product_service.py | Corrected product service                |
| backend/race_simulator.py        | Controlled concurrent execution          |
| backend/detector.py              | Consistency violation detection          |
| backend/recorder.py              | Structured event recording               |
| backend/trace_store.py           | JSON trace persistence and validation    |
| backend/replay_engine.py         | Deterministic execution replay           |
| backend/failure_predicate.py     | Target failure verification              |
| backend/delta_debugger.py        | DDMin algorithm                          |
| backend/minimizer.py             | Execution trace minimization             |
| backend/test_generator.py        | Executable regression generation         |
| backend/regression_runner.py     | Isolated regression subprocess execution |
| backend/app.py                   | REST APIs and frontend serving           |

## Consistency Failure Scenario

1. Customer A requests a product and experiences a cache miss.
2. Customer A reads the original product price of INR 50,000.
3. Administrator B updates the database price to INR 40,000.
4. The cached product is invalidated.
5. Customer A resumes execution and writes the outdated product into the cache.
6. Customer C reads the stale cached product.
7. The detector identifies the consistency violation.

The observed product version is 91, while the latest expected version is 92.

## Debugging Pipeline

Concurrent execution → Event recording → Failure detection → Deterministic replay → Trace minimization → Regression generation → Regression verification.

The original trace contains 14 events.

Delta Debugging reduces the execution trace to 8 events while preserving the target failure.

The minimized trace is converted into an executable Python regression test.

## Cache Correction

The corrected product service uses per-product generation tracking and synchronization.

A reader captures the current generation before retrieving the database record. Before publishing that record into the cache, the service checks whether the generation remains unchanged.

If a concurrent update has changed the generation, the stale cache insertion is prevented.

This addresses the demonstrated stale-cache-write race within the supported service execution model.

## REST API Endpoints

| Method | Endpoint                   | Purpose                               |
| ------ | -------------------------- | ------------------------------------- |
| GET    | /api/health                | Application health                    |
| GET    | /api/traces                | List available traces                 |
| GET    | /api/traces/{trace_name}   | Retrieve execution trace              |
| POST   | /api/replay/{trace_name}   | Replay recorded execution             |
| POST   | /api/minimize              | Minimize original trace               |
| POST   | /api/generate-test         | Generate regression source            |
| GET    | /api/generated-test        | Retrieve generated Python             |
| POST   | /api/run-regression/{mode} | Execute buggy or fixed implementation |

## Container Architecture

The application and MySQL run as separate containers on the same Docker Compose network.

The application connects to MySQL using the service name `mysql` and internal port `3306`.

The dashboard is exposed locally at `http://127.0.0.1:5051`.

MySQL data is retained using a named persistent volume.

## Design Principles

- Separation of concerns.
- Deterministic testing.
- Failure preservation.
- Controlled concurrent execution.
- Reproducible development environments.
- Explicit validation and error handling.
- Measurable performance.

## Scope

STALETRACE is a local MVP demonstrating consistency debugging for a supported stale-read scenario. It is not a general-purpose distributed tracing platform or a production-ready multi-node cache consistency system.
