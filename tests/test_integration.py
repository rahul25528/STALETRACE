import json
import pytest

from decimal import Decimal

from backend.db import get_product

from backend.detector import StaleDataDetector

from backend.race_simulator import run_simulation

from backend.product_service import (
    fetch_product,
    update_price,
    product_cache
)


@pytest.fixture(autouse=True)
def isolate_test():

    product_cache.clear()

    original = get_product(1)

    assert original is not None

    try:

        yield original

    finally:

        current = get_product(1)

        if current["price"] != original["price"]:

            assert update_price(
                1,
                original["price"]
            )

        product_cache.clear()


def test_database_connectivity():

    product = get_product(1)

    assert product is not None
    assert product["product_id"] == 1
    assert product["product_name"] == "Smartphone"
    assert product["version"] >= 1


def test_sequential_cache_consistency():

    detector = StaleDataDetector()

    original = fetch_product(1)

    assert original is not None

    new_price = original["price"] + Decimal("1000.00")

    assert update_price(1, new_price)

    assert 1 not in product_cache.get_keys()

    observed = fetch_product(1)
    expected = get_product(1)

    assert observed["price"] == new_price

    assert observed["version"] == original["version"] + 1

    assert detector.detect(observed, expected) is None


def test_end_to_end_stale_read_detection():

    original = get_product(1)

    report = run_simulation()

    assert report is not None

    assert report["bug_type"] == "STALE_READ"

    assert report["status"] == "DETECTED"

    assert report["product_id"] == 1

    assert report["version_lag"] == 1

    assert (
        report["observed"]["version"]
        == original["version"]
    )

    assert (
        report["expected"]["version"]
        == original["version"] + 1
    )

    assert Decimal(
        report["observed"]["price"]
    ) == original["price"]

    assert Decimal(
        report["expected"]["price"]
    ) == Decimal("40000.00")

    assert Decimal(
        report["price_difference"]
    ) == original["price"] - Decimal("40000.00")


def test_bug_report_serialization():

    report = run_simulation()

    assert report is not None

    json_report = json.dumps(report)

    restored_report = json.loads(json_report)

    assert restored_report == report


def test_simulation_cleanup():

    original = get_product(1)

    report = run_simulation()

    assert report is not None

    restored = get_product(1)

    assert restored["price"] == original["price"]

    assert restored["version"] == original["version"] + 2

    assert 1 not in product_cache.get_keys()