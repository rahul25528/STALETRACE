import json
import pytest

from decimal import Decimal
from concurrent.futures import ThreadPoolExecutor

from backend.event import EventType
from backend.recorder import EventRecorder


def test_record_event():

    recorder = EventRecorder()

    event = recorder.record(
        "A",
        EventType.DB_READ,
        1,
        {"version": 11}
    )

    assert event.sequence == 1
    assert event.request_id == "A"
    assert event.operation == EventType.DB_READ
    assert event.product_id == 1
    assert event.payload["version"] == 11
    assert recorder.count() == 1


def test_event_sequence():

    recorder = EventRecorder()

    for i in range(5):

        recorder.record(
            "A",
            EventType.DB_READ,
            i + 1
        )

    events = recorder.get_events()

    sequences = [
        event.sequence
        for event in events
    ]

    assert sequences == [1, 2, 3, 4, 5]


def test_empty_recorder():

    recorder = EventRecorder()

    assert recorder.count() == 0
    assert recorder.get_events() == []
    assert recorder.to_list() == []


def test_payload_isolation():

    recorder = EventRecorder()

    payload = {
        "price": "50000.00",
        "version": 11
    }

    event = recorder.record(
        "A",
        EventType.DB_READ,
        1,
        payload
    )

    # Modify original payload
    payload["version"] = 12

    # Modify returned event
    event.payload["version"] = 13

    # Modify retrieved snapshot
    events = recorder.get_events()
    events[0].payload["version"] = 14

    # Recorded event must remain unchanged
    assert (
        recorder.get_events()[0]
        .payload["version"] == 11
    )


def test_decimal_serialization():

    recorder = EventRecorder()

    recorder.record(
        "A",
        EventType.DB_READ,
        1,
        {
            "price": Decimal("50000.00"),
            "version": 11
        }
    )

    serialized = json.dumps(
        recorder.to_list()
    )

    restored = json.loads(serialized)

    assert (
        restored[0]["payload"]["price"]
        == "50000.00"
    )

    assert (
        restored[0]["operation"]
        == "DB_READ"
    )


def test_invalid_event_type():

    recorder = EventRecorder()

    with pytest.raises(ValueError):

        recorder.record(
            "A",
            "INVALID_OPERATION",
            1
        )

    assert recorder.count() == 0


def test_concurrent_event_recording():

    recorder = EventRecorder()

    def worker(worker_id):

        for i in range(100):

            recorder.record(
                request_id=f"worker-{worker_id}",
                operation=EventType.DB_READ,
                product_id=1,
                payload={"iteration": i}
            )

    with ThreadPoolExecutor(
        max_workers=5
    ) as executor:

        list(executor.map(worker, range(5)))

    events = recorder.get_events()

    sequences = [
        event.sequence
        for event in events
    ]

    assert recorder.count() == 500

    assert len(set(sequences)) == 500

    assert sequences == list(range(1, 501))

    assert len({
        event.request_id
        for event in events
    }) == 5