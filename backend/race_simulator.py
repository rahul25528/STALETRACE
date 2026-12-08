import json

from threading import Event
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

from backend.db import get_product
from backend.detector import StaleDataDetector

from backend.product_service import (
    fetch_product,
    update_price,
    product_cache
)


def run_simulation():

    product_id = 1
    new_price = Decimal("40000.00")

    product_cache.clear()

    original = get_product(product_id)

    if original is None:
        raise RuntimeError("Sample product not found")

    reader_has_read = Event()
    writer_has_finished = Event()

    detector = StaleDataDetector()

    print("\nINITIAL DATABASE STATE:")
    print(original)

    def pause_reader():

        print("\n[A] Database read completed")
        print("[A] Paused before cache insertion")

        reader_has_read.set()

        if not writer_has_finished.wait(timeout=15):
            raise TimeoutError("Writer did not finish")

        print("\n[A] Resuming cache insertion")

    def customer_a():

        print("\n[A] Customer requests product")

        product = fetch_product(
            product_id,
            after_db_read=pause_reader
        )

        print("[A] Product returned:", product)

        return product

    def administrator_b():

        if not reader_has_read.wait(timeout=15):
            raise TimeoutError("Reader did not finish")

        print("\n[B] Administrator updates price")

        if not update_price(product_id, new_price):
            raise RuntimeError("Product update failed")

        print("[B] Database update completed")
        print("[B] Cache invalidation completed")

        writer_has_finished.set()

    try:

        with ThreadPoolExecutor(max_workers=2) as executor:

            reader = executor.submit(customer_a)
            writer = executor.submit(administrator_b)

            reader.result()
            writer.result()

        print("\n[C] Another customer requests product")

        customer_result = fetch_product(product_id)

        database_result = get_product(product_id)

        print("\nCUSTOMER RECEIVED:")
        print(customer_result)

        print("\nACTUAL DATABASE STATE:")
        print(database_result)

        print("\nCACHE STATISTICS:")
        print(product_cache.get_stats())

        # Automatic stale-data detection
        report = detector.detect(
            observed=customer_result,
            expected=database_result
        )

        if report is not None:

            print("\nSTALE-DATA BUG DETECTED!")

            print("\nSTRUCTURED BUG REPORT:")

            print(json.dumps(report, indent=4))

        else:

            print("\nNO STALE-DATA BUG FOUND")

        # Return report for future automated testing
        return report

    finally:

        print("\nRestoring original product price")

        if not update_price(product_id, original["price"]):
            raise RuntimeError("Product restoration failed")


if __name__ == "__main__":

    run_simulation()