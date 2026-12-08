import pytest

from decimal import Decimal
from backend.detector import StaleDataDetector


def make_product(version, price, product_id=1):

    return {
        "product_id": product_id,
        "product_name": "Smartphone",
        "price": Decimal(str(price)),
        "stock_quantity": 100,
        "version": version
    }


def test_stale_data_detection():

    detector = StaleDataDetector()

    observed = make_product(7, 50000)
    expected = make_product(8, 40000)

    report = detector.detect(observed, expected)

    assert report is not None
    assert report["bug_type"] == "STALE_READ"
    assert report["status"] == "DETECTED"
    assert report["version_lag"] == 1

    assert Decimal(
        report["price_difference"]
    ) == Decimal("10000")


def test_fresh_data():

    detector = StaleDataDetector()

    observed = make_product(8, 40000)
    expected = make_product(8, 40000)

    assert detector.detect(observed, expected) is None


def test_multiple_version_lag():

    detector = StaleDataDetector()

    observed = make_product(3, 50000)
    expected = make_product(8, 40000)

    report = detector.detect(observed, expected)

    assert report["version_lag"] == 5


def test_stale_data_with_same_price():

    detector = StaleDataDetector()

    observed = make_product(7, 40000)
    expected = make_product(8, 40000)

    report = detector.detect(observed, expected)

    assert report is not None
    assert report["version_lag"] == 1

    assert Decimal(
        report["price_difference"]
    ) == Decimal("0")


def test_missing_product_data():

    detector = StaleDataDetector()

    expected = make_product(8, 40000)

    with pytest.raises(ValueError):
        detector.detect(None, expected)


def test_mismatched_product_ids():

    detector = StaleDataDetector()

    observed = make_product(7, 50000, product_id=1)
    expected = make_product(8, 40000, product_id=2)

    with pytest.raises(ValueError):
        detector.detect(observed, expected)