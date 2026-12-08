import pytest

from copy import deepcopy

from backend.recorder import EventRecorder

from backend.failure_predicate import (
    FailurePredicate,
    FailureSignature,
    Outcome
)


@pytest.fixture
def sample_trace():

    product = {
        "product_id": 1,
        "product_name": "Smartphone",
        "price": "50000.00",
        "stock_quantity": 100,
        "version": 91
    }

    recorder = EventRecorder()

    operations = [

        ("A", "REQUEST_START", {
            "action": "FETCH"
        }),

        ("A", "CACHE_MISS", {}),

        ("A", "DB_READ", {}),

        ("B", "REQUEST_START", {
            "action": "UPDATE_PRICE",
            "new_price": "40000.00"
        }),

        ("B", "DB_UPDATE", {
            "new_price": "40000.00"
        }),

        ("B", "CACHE_INVALIDATE", {}),

        ("B", "REQUEST_END", {
            "updated": True
        }),

        ("A", "CACHE_WRITE", {}),

        ("A", "REQUEST_END", {}),

        ("C", "REQUEST_START", {
            "action": "FETCH"
        }),

        ("C", "CACHE_HIT", {}),

        ("C", "REQUEST_END", {}),

        ("DETECTOR", "DB_READ", {
            "role": "reference"
        }),

        ("DETECTOR", "STALE_READ", {})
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
            "products": [product],
            "cache_capacity": 2,
            "cache_entries": []
        },

        "events": recorder.to_list(),

        "bug_report": None
    }


def test_original_trace_fails(sample_trace):

    predicate = FailurePredicate(sample_trace)

    assert predicate.evaluate(
        sample_trace["events"]
    ) == Outcome.FAIL

    assert isinstance(
        predicate.target,
        FailureSignature
    )

    assert predicate.target.request_id == "C"

    assert predicate.target.sequence == 12

    assert predicate.target.observed_version == 91

    assert predicate.target.expected_version == 92


def test_remove_diagnostic_events(sample_trace):

    predicate = FailurePredicate(sample_trace)

    candidate = [
        event
        for event in sample_trace["events"]
        if event["request_id"] != "DETECTOR"
    ]

    assert len(candidate) == 12

    assert predicate.evaluate(
        candidate
    ) == Outcome.FAIL


def test_remove_writer_request(sample_trace):

    predicate = FailurePredicate(sample_trace)

    candidate = [
        event
        for event in sample_trace["events"]
        if event["request_id"] != "B"
    ]

    assert predicate.evaluate(
        candidate
    ) == Outcome.PASS


def test_missing_required_operation(sample_trace):

    predicate = FailurePredicate(sample_trace)

    candidate = [
        event
        for event in sample_trace["events"]
        if not (
            event["request_id"] == "A"
            and event["operation"] == "DB_READ"
        )
    ]

    assert predicate.evaluate(
        candidate
    ) == Outcome.UNRESOLVED


def test_invalid_event_structure(sample_trace):

    predicate = FailurePredicate(sample_trace)

    candidate = deepcopy(
        sample_trace["events"]
    )

    candidate[0]["operation"] = "INVALID_OPERATION"

    assert predicate.evaluate(
        candidate
    ) == Outcome.UNRESOLVED


def test_different_failure_not_accepted(sample_trace):

    predicate = FailurePredicate(sample_trace)

    candidate = deepcopy(
        sample_trace["events"]
    )

    # Change the failing request identity
    for event in candidate:

        if event["request_id"] == "C":

            event["request_id"] = "D"

    # A stale-read bug still occurs, but it is
    # not the original target failure.
    assert predicate.evaluate(
        candidate
    ) == Outcome.PASS


def test_original_trace_not_modified(sample_trace):

    original = deepcopy(sample_trace)

    predicate = FailurePredicate(sample_trace)

    candidate = deepcopy(
        sample_trace["events"]
    )

    candidate.pop()

    predicate.evaluate(candidate)

    assert sample_trace == original

    assert len(sample_trace["events"]) == 14


def test_reject_non_failing_baseline(sample_trace):

    sample_trace["events"] = [
        event
        for event in sample_trace["events"]
        if event["request_id"] != "B"
    ]

    with pytest.raises(
        ValueError,
        match="Original trace does not reproduce a bug"
    ):

        FailurePredicate(sample_trace)


def test_ignore_saved_bug_report(sample_trace):

    # Supply an incorrect historical report
    sample_trace["bug_report"] = {
        "bug_type": "INCORRECT_REPORT"
    }

    predicate = FailurePredicate(sample_trace)

    assert predicate.target.bug_type == "STALE_READ"

    assert predicate.evaluate(
        sample_trace["events"]
    ) == Outcome.FAIL