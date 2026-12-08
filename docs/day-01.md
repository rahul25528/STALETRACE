
# Day 1 — Project Foundation and Cache Engine

## Objective

Establish the development environment, database infrastructure and core caching components required for STALETRACE.

## Environment

- Operating System: Windows
- Programming Language: Python 3.14.3
- Database: MySQL 8.4.13
- Containerization: Docker
- Testing Framework: Pytest 9.2.0

## Completed Tasks

- Initialized Git repository.
- Created modular project structure.
- Configured Docker Compose.
- Configured environment variables.
- Created MySQL database and products table.
- Inserted five sample product records.
- Implemented Python database connectivity.
- Implemented a basic HashMap-based cache.
- Implemented the Cache-Aside pattern.
- Implemented a custom LRU cache.
- Created automated unit tests.

## LRU Cache Design

The LRU cache combines two data structures:

1. HashMap for average O(1) key lookup.
2. Doubly Linked List for constant-time node insertion, removal and access-order maintenance.

Dummy head and tail nodes simplify linked-list operations.

The implementation supports:

- Data retrieval
- Data insertion
- Data updates
- Cache invalidation
- Cache eviction
- Cache clearing
- Usage statistics
- Access-order tracking

Complexity estimates exclude the cost of copying variable-sized values.

## LRU Demonstration

Cache capacity: 2

Request sequence: [1, 2, 1, 3, 2]

| Metric           | Result |
| ---------------- | -----: |
| Cache Hits       |      1 |
| Cache Misses     |      4 |
| Evictions        |      2 |
| Final Cache Size |      2 |
| Hit Rate         |    20% |

## Automated Testing

- Basic cache tests: 7 passed
- LRU cache tests: 11 passed
- Total tests: 18
- Failed tests: 0
- Observed execution time: 0.16 seconds

## Engineering Concepts

- Object-oriented programming
- Separation of concerns
- HashMap
- Doubly Linked List
- LRU eviction
- Cache-Aside design pattern
- Cache invalidation
- Parameterized SQL queries
- Data isolation
- Unit testing
- Boundary condition testing
- Dependency management

## Current Limitations

- Cache implementations are not thread-safe.
- Stale-data detection is not implemented.
- Event recording and replay are not implemented.
- Performance benchmarking is pending.
- Distributed application behavior has not yet been simulated.

## Next Milestone

Day 2: Implement controlled concurrency, simulate cache consistency race conditions and detect stale-data violations.
