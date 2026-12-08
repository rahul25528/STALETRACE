import pytest

from copy import deepcopy

from backend.detector import StaleDataDetector
from backend.recorder import EventRecorder
from backend.trace_store import TraceStore

from backend.replay_engine import (
    ReplayEngine,
    ReplayError
)


@pytest.fixture
def sample_trace():

    original = {
        "product_id": 1,
        "product_name": "Smartphone",
        "price": "50000.00",
        "stock_quantity": 100,
        "version": 91
    }

    updated = {
        **original,
        "price": "40000.00",
        "version": 92
    }

    recorder = EventRecorder()

    report = StaleDataDetector().detect(
        original,
        updated
    )

    operations = [
        ("A", "REQUEST_START", {
            "action": "FETCH"
        }),

        ("A", "CACHE_MISS", {}),

        ("A", "DB_READ", {
            "product": original
        }),

        ("B", "REQUEST_START", {
            "action": "UPDATE_PRICE",
            "new_price": "40000.00"
        }),

        ("B", "DB_UPDATE", {
            "new_price": "40000.00",
            "product": updated
        }),

        ("B", "CACHE_INVALIDATE", {}),

        ("B", "REQUEST_END", {
            "updated": True
        }),

        ("A", "CACHE_WRITE", {
            "product": original
        }),

        ("A", "REQUEST_END", {
            "product": original
        }),

        ("C", "REQUEST_START", {
            "action": "FETCH"
        }),

        ("C", "CACHE_HIT", {
            "product": original
        }),

        ("C", "REQUEST_END", {
            "product": original
        }),

        ("DETECTOR", "DB_READ", {
            "role": "reference",
            "product": updated
        }),

        ("DETECTOR", "STALE_READ", {
            "report": report
        })
    ]

    for request_id, operation, payload in operations:

        recorder.record(
            request_id=request_id,
            operation=operation,
            product_id=1,
            payload=payload
        )

    return {
        "schema_version": 1,

        "initial_state": {
            "products": [original],
            "cache_capacity": 2,
            "cache_entries": []
        },

        "events": recorder.to_list(),

        "bug_report": report
    }


def test_reproduce_stale_read(sample_trace):

    result = ReplayEngine().replay(sample_trace)

    assert result["status"] == "BUG_REPRODUCED"

    assert result["violation_count"] == 1

    assert result["events_processed"] == 14

    report = result["bug_report"]

    assert report["bug_type"] == "STALE_READ"

    assert report["observed"]["version"] == 91

    assert report["expected"]["version"] == 92

    assert report["version_lag"] == 1

    assert report["price_difference"] == "10000.00"

    assert result["violations"][0]["request_id"] == "C"

    assert report == sample_trace["bug_report"]


def test_deterministic_repeated_replay(sample_trace):

    engine = ReplayEngine()

    original_trace = deepcopy(sample_trace)

    first_result = engine.replay(sample_trace)

    for _ in range(10):

        assert engine.replay(sample_trace) == first_result

    # Replay must not modify the input trace
    assert sample_trace == original_trace


def test_replay_ignores_recorded_bug_report(sample_trace):

    sample_trace["bug_report"] = None

    sample_trace["events"] = [
        event
        for event in sample_trace["events"]
        if event["request_id"] != "DETECTOR"
    ]

    # Remove recorded response values as well
    for event in sample_trace["events"]:

        event["payload"].pop("product", None)

    result = ReplayEngine().replay(sample_trace)

    assert result["status"] == "BUG_REPRODUCED"

    assert result["bug_report"]["version_lag"] == 1

    assert result["violation_count"] == 1


def test_replay_without_database_update(sample_trace):

    # Remove the administrator's entire request
    sample_trace["events"] = [
        event
        for event in sample_trace["events"]
        if event["request_id"] != "B"
    ]

    result = ReplayEngine().replay(sample_trace)

    assert result["status"] == "NO_BUG"

    assert result["bug_report"] is None

    assert result["violation_count"] == 0


def test_missing_database_read(sample_trace):

    sample_trace["events"] = [
        event
        for event in sample_trace["events"]
        if not (
            event["request_id"] == "A"
            and event["operation"] == "DB_READ"
        )
    ]

    with pytest.raises(
        ReplayError,
        match="prior DB_READ"
    ):

        ReplayEngine().replay(sample_trace)


def test_missing_cache_write(sample_trace):

    sample_trace["events"] = [
        event
        for event in sample_trace["events"]
        if event["operation"] != "CACHE_WRITE"
    ]

    with pytest.raises(
        ReplayError,
        match="Cache lookup outcome"
    ):

        ReplayEngine().replay(sample_trace)


def test_overlapping_read_is_not_stale(sample_trace):

    # Keep only Customer A and Administrator B
    sample_trace["events"] = [
        event
        for event in sample_trace["events"]
        if event["request_id"] in ("A", "B")
    ]

    result = ReplayEngine().replay(sample_trace)

    assert result["status"] == "NO_BUG"

    assert result["violation_count"] == 0


def test_replay_saved_json_trace(
    tmp_path,
    sample_trace
):

    path = tmp_path / "replay_trace.json"

    TraceStore.save_trace(sample_trace, path)

    loaded_trace = TraceStore.load_trace(path)

    result = ReplayEngine().replay(loaded_trace)

    assert result["status"] == "BUG_REPRODUCED"

    assert (
        result["bug_report"]
        == sample_trace["bug_report"]
    )