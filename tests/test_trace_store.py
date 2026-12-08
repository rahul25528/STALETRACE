import json
import pytest

from copy import deepcopy

from backend.trace_store import TraceStore


@pytest.fixture
def sample_trace():

    product = {
        "product_id": 1,
        "product_name": "Smartphone",
        "price": "50000.00",
        "stock_quantity": 100,
        "version": 11
    }

    return {
        "schema_version": 1,

        "initial_state": {
            "products": [product],
            "cache_capacity": 2,
            "cache_entries": []
        },

        "events": [
            {
                "sequence": 1,
                "timestamp_ns": 100,
                "request_id": "A",
                "operation": "DB_READ",
                "product_id": 1,
                "payload": {
                    "product": deepcopy(product)
                }
            }
        ],

        "bug_report": None
    }


def test_save_and_load_trace(tmp_path, sample_trace):

    path = tmp_path / "traces" / "test_trace.json"

    saved_path = TraceStore.save_trace(
        sample_trace,
        path
    )

    assert saved_path.exists()

    loaded_trace = TraceStore.load_trace(path)

    assert loaded_trace == sample_trace


def test_overwrite_existing_trace(tmp_path, sample_trace):

    path = tmp_path / "test_trace.json"

    TraceStore.save_trace(sample_trace, path)

    sample_trace["events"][0]["request_id"] = "B"

    TraceStore.save_trace(sample_trace, path)

    loaded = TraceStore.load_trace(path)

    assert loaded["events"][0]["request_id"] == "B"


def test_invalid_schema_version(sample_trace):

    sample_trace["schema_version"] = 99

    with pytest.raises(ValueError):
        TraceStore.validate_trace(sample_trace)


def test_invalid_event_sequence(sample_trace):

    duplicate = deepcopy(
        sample_trace["events"][0]
    )

    sample_trace["events"].append(duplicate)

    with pytest.raises(ValueError):
        TraceStore.validate_trace(sample_trace)


def test_sequence_gaps_allowed(sample_trace):

    another_event = deepcopy(
        sample_trace["events"][0]
    )

    another_event["sequence"] = 5

    sample_trace["events"].append(another_event)

    assert TraceStore.validate_trace(
        sample_trace
    ) is True


def test_invalid_operation(sample_trace):

    sample_trace["events"][0]["operation"] = (
        "UNKNOWN_OPERATION"
    )

    with pytest.raises(ValueError):
        TraceStore.validate_trace(sample_trace)


def test_corrupted_json(tmp_path):

    path = tmp_path / "corrupted.json"

    path.write_text(
        '{"schema_version":',
        encoding="utf-8"
    )

    with pytest.raises(json.JSONDecodeError):
        TraceStore.load_trace(path)