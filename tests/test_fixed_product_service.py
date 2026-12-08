from copy import deepcopy
from decimal import Decimal
from threading import Event
from concurrent.futures import ThreadPoolExecutor

import pytest

from backend import fixed_product_service as service
from backend.lru_cache import LRUCache


@pytest.fixture
def database(monkeypatch):

    products = {
        1: {
            "product_id": 1,
            "product_name": "Smartphone",
            "price": Decimal("50000.00"),
            "stock_quantity": 100,
            "version": 1
        },
        2: {
            "product_id": 2,
            "product_name": "Laptop",
            "price": Decimal("75000.00"),
            "stock_quantity": 50,
            "version": 1
        }
    }

    def fake_get_product(product_id):

        return deepcopy(products.get(product_id))

    def fake_update_price(product_id, new_price):

        if product_id not in products:
            return False

        products[product_id]["price"] = Decimal(
            str(new_price)
        )

        products[product_id]["version"] += 1

        return True

    monkeypatch.setattr(
        service,
        "get_product",
        fake_get_product
    )

    monkeypatch.setattr(
        service,
        "update_product_price",
        fake_update_price
    )

    monkeypatch.setattr(
        service,
        "product_cache",
        LRUCache(capacity=2)
    )

    monkeypatch.setattr(
        service,
        "product_generations",
        {}
    )

    return products


# Test 1: Normal cache behavior
def test_fixed_service_cache_hit(database):

    first = service.fetch_product(1)

    second = service.fetch_product(1)

    assert first == second

    stats = service.product_cache.get_stats()

    assert stats["hits"] == 1

    assert stats["misses"] == 1


# Test 2: Successful update and invalidation
def test_fixed_service_update(database):

    service.fetch_product(1)

    assert service.update_price(
        1, Decimal("40000.00")
    )

    assert service.product_generations[1] == 1

    assert 1 not in service.product_cache.get_keys()

    product = service.fetch_product(1)

    assert product["price"] == Decimal("40000.00")

    assert product["version"] == 2


# Test 3: Failed update does not increase generation
def test_failed_update_preserves_generation(database):

    service.fetch_product(1)

    updated = service.update_price(
        999, Decimal("1000.00")
    )

    assert updated is False

    assert 999 not in service.product_generations

    assert 1 in service.product_cache.get_keys()


# Test 4: Prevent stale cache insertion
def test_stale_cache_write_prevented(database):

    def update_during_read():

        assert service.update_price(
            1, Decimal("40000.00")
        )

    original = service.fetch_product(
        1,
        after_db_read=update_during_read
    )

    assert original["version"] == 1

    assert 1 not in service.product_cache.get_keys()

    fresh = service.fetch_product(1)

    assert fresh["version"] == 2

    assert fresh["price"] == Decimal("40000.00")


# Test 5: Updates to unrelated products
def test_product_generation_isolation(database):

    def update_other_product():

        assert service.update_price(
            2, Decimal("70000.00")
        )

    product = service.fetch_product(
        1,
        after_db_read=update_other_product
    )

    assert product["version"] == 1

    assert 1 in service.product_cache.get_keys()

    assert service.product_generations.get(1, 0) == 0

    assert service.product_generations[2] == 1


# Test 6: Real concurrent execution
def test_concurrent_stale_write_prevention(database):

    reader_ready = Event()

    writer_finished = Event()

    def pause_reader():

        reader_ready.set()

        if not writer_finished.wait(timeout=10):

            raise TimeoutError(
                "Writer did not finish"
            )

    def reader():

        return service.fetch_product(
            1,
            after_db_read=pause_reader
        )

    def writer():

        try:

            if not reader_ready.wait(timeout=10):

                raise TimeoutError(
                    "Reader did not finish database read"
                )

            return service.update_price(
                1,
                Decimal("40000.00")
            )

        finally:

            writer_finished.set()

    with ThreadPoolExecutor(max_workers=2) as executor:

        reader_future = executor.submit(reader)

        writer_future = executor.submit(writer)

        assert writer_future.result(timeout=15)

        old_product = reader_future.result(timeout=15)

    assert old_product["version"] == 1

    assert 1 not in service.product_cache.get_keys()

    latest_product = service.fetch_product(1)

    assert latest_product["version"] == 2

    assert latest_product["price"] == Decimal(
        "40000.00"
    )