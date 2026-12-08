import json

from decimal import Decimal

from backend.db import get_product
from backend.race_simulator import run_recorded_simulation


def test_real_execution_trace():

    original = get_product(1)

    trace = run_recorded_simulation()

    events = trace["events"]

    assert trace["schema_version"] == 1

    # Verify initial state
    initial_product = trace["initial_state"]["products"][0]

    assert initial_product["product_id"] == 1

    assert (
        initial_product["version"]
        == original["version"]
    )

    assert trace["initial_state"]["cache_entries"] == []

    # Verify event count and sequence
    assert len(events) == 14

    assert [
        event["sequence"]
        for event in events
    ] == list(range(1, 15))

    # Verify exact execution ordering
    expected_operations = [
        ("A", "REQUEST_START"),
        ("A", "CACHE_MISS"),
        ("A", "DB_READ"),
        ("B", "REQUEST_START"),
        ("B", "DB_UPDATE"),
        ("B", "CACHE_INVALIDATE"),
        ("B", "REQUEST_END"),
        ("A", "CACHE_WRITE"),
        ("A", "REQUEST_END"),
        ("C", "REQUEST_START"),
        ("C", "CACHE_HIT"),
        ("C", "REQUEST_END"),
        ("DETECTOR", "DB_READ"),
        ("DETECTOR", "STALE_READ")
    ]

    actual_operations = [
        (
            event["request_id"],
            event["operation"]
        )
        for event in events
    ]

    assert actual_operations == expected_operations

    # Verify recorded product versions
    database_read = events[2]["payload"]["product"]

    database_update = events[4]["payload"]["product"]

    cache_write = events[7]["payload"]["product"]

    cache_hit = events[10]["payload"]["product"]

    assert (
        database_update["version"]
        == database_read["version"] + 1
    )

    assert cache_write == database_read

    assert cache_hit == cache_write

    # Verify detected bug
    report = trace["bug_report"]

    assert report["bug_type"] == "STALE_READ"

    assert report["version_lag"] == 1

    assert events[-1]["payload"]["report"] == report

    # Verify JSON compatibility
    serialized = json.dumps(trace)

    assert json.loads(serialized) == trace

    # Verify database restoration
    restored = get_product(1)

    assert restored["price"] == Decimal(
        initial_product["price"]
    )