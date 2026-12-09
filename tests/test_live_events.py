from concurrent.futures import ThreadPoolExecutor

import pytest

from flask import Flask

from backend.live_events import LiveEventStore
from backend.live_api import create_live_blueprint


# ==========================================
# TEST 1: BOUNDED EVENT STORAGE
# ==========================================

def test_bounded_event_store():

    store = LiveEventStore(capacity=3)

    for index in range(5):

        store.record(
            request_id=str(index),
            operation="DB_READ",
            product_id=6
        )

    result = store.read()

    assert [
        event["sequence"]
        for event in result["events"]
    ] == [3, 4, 5]

    stats = store.get_stats()

    assert stats["total_recorded"] == 5
    assert stats["retained_events"] == 3
    assert stats["discarded_events"] == 2
    assert result["missed_events"] == 2


# ==========================================
# TEST 2: PAYLOAD ISOLATION
# ==========================================

def test_event_payload_isolation():

    store = LiveEventStore()

    payload = {
        "product": {
            "version": 1
        }
    }

    store.record(
        request_id="A",
        operation="DB_READ",
        product_id=6,
        payload=payload
    )

    payload["product"]["version"] = 99

    result = store.read()

    assert (
        result["events"][0]["payload"]
        ["product"]["version"] == 1
    )

    result["events"][0]["payload"][
        "product"
    ]["version"] = 100

    assert (
        store.read()["events"][0]["payload"]
        ["product"]["version"] == 1
    )


# ==========================================
# TEST 3: CONCURRENT EVENT RECORDING
# ==========================================

def test_concurrent_live_events():

    store = LiveEventStore(capacity=1000)

    def record_event(index):

        store.record(
            request_id=str(index),
            operation="CACHE_HIT",
            product_id=6
        )

    with ThreadPoolExecutor(
        max_workers=8
    ) as executor:

        list(
            executor.map(
                record_event,
                range(500)
            )
        )

    events = store.read(
        limit=1000
    )["events"]

    assert len(events) == 500

    assert [
        event["sequence"]
        for event in events
    ] == list(range(1, 501))


# ==========================================
# TEST 4: INCREMENTAL RETRIEVAL
# ==========================================

def test_incremental_live_events():

    store = LiveEventStore()

    for index in range(10):

        store.record(
            request_id=str(index),
            operation="DB_READ"
        )

    result = store.read(
        after=5,
        limit=3
    )

    assert [
        event["sequence"]
        for event in result["events"]
    ] == [6, 7, 8]

    assert result["next_after"] == 8
    assert result["has_more"] is True


# ==========================================
# TEST 5: INVALID PARAMETERS
# ==========================================

@pytest.mark.parametrize(
    "after,limit",
    [
        (-1, 100),
        (0, 0),
        (0, 1001)
    ]
)
def test_invalid_event_parameters(after, limit):

    store = LiveEventStore()

    with pytest.raises(ValueError):

        store.read(
            after=after,
            limit=limit
        )


# ==========================================
# TEST 6: MONITORING ENDPOINT ISOLATION
# ==========================================

def test_monitoring_endpoint_isolation():

    app = Flask(__name__)

    app.register_blueprint(
        create_live_blueprint()
    )

    client = app.test_client()

    response = client.get(
        "/api/live/events"
    )

    assert response.status_code == 200
    assert response.get_json()["events"] == []

    response = client.get(
        "/api/live/events/stats"
    )

    assert (
        response.get_json()["stats"]
        ["total_recorded"] == 0
    )


# ==========================================
# TEST 7: API INSTRUMENTATION
# ==========================================

def test_product_read_instrumentation(monkeypatch):

    product = {
        "product_id": 6,
        "product_name": "Test Product",
        "price": "1210.00",
        "stock_quantity": 70,
        "version": 2
    }

    database_reads = []

    def fake_get_product(product_id):

        database_reads.append(product_id)

        return product.copy()

    monkeypatch.setattr(
        "backend.live_api.get_product",
        fake_get_product
    )

    app = Flask(__name__)

    app.register_blueprint(
        create_live_blueprint()
    )

    client = app.test_client()

    first = client.get(
        "/api/live/products/6"
    )

    second = client.get(
        "/api/live/products/6"
    )

    assert first.get_json()["source"] == "DATABASE"

    assert second.get_json()["source"] == "CACHE"

    assert database_reads == [6]

    events = client.get(
        "/api/live/events"
    ).get_json()["events"]

    assert [
        event["operation"]
        for event in events
    ] == [
        "REQUEST_START",
        "CACHE_MISS",
        "DB_READ",
        "CACHE_WRITE",
        "REQUEST_END",
        "REQUEST_START",
        "CACHE_HIT",
        "REQUEST_END"
    ]

    first_id = first.headers["X-Request-ID"]

    second_id = second.headers["X-Request-ID"]

    assert first_id != second_id

    assert all(
        event["request_id"] == first_id
        for event in events[:5]
    )

    assert all(
        event["request_id"] == second_id
        for event in events[5:]
    )
