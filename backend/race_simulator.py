import json

from threading import Event
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

from backend.db import get_product
from backend.detector import StaleDataDetector
from backend.event import EventType
from backend.recorder import EventRecorder

from backend.product_service import (
    fetch_product,
    update_price,
    product_cache
)


def run_recorded_simulation():

    product_id = 1
    new_price = Decimal("40000.00")

    product_cache.clear()

    original = get_product(product_id)

    if original is None:
        raise RuntimeError("Sample product not found")

    # Capture initial state
    initial_state = {
        "products": [
            {
                **original,
                "price": str(original["price"])
            }
        ],
        "cache_capacity": product_cache.capacity,
        "cache_entries": []
    }

    # Create independent recorder for this simulation
    recorder = EventRecorder()

    detector = StaleDataDetector()

    reader_has_read = Event()
    writer_has_finished = Event()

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
            after_db_read=pause_reader,
            recorder=recorder,
            request_id="A"
        )

        print("[A] Product returned:", product)

        return product

    def administrator_b():

        if not reader_has_read.wait(timeout=15):
            raise TimeoutError("Reader did not finish")

        print("\n[B] Administrator updates price")

        updated = update_price(
            product_id,
            new_price,
            recorder=recorder,
            request_id="B"
        )

        if not updated:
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

        # Customer C begins after A and B finish
        print("\n[C] Another customer requests product")

        customer_result = fetch_product(
            product_id,
            recorder=recorder,
            request_id="C"
        )

        database_result = get_product(product_id)

        recorder.record(
            request_id="DETECTOR",
            operation=EventType.DB_READ,
            product_id=product_id,
            payload={
                "role": "reference",
                "product": database_result
            }
        )

        print("\nCUSTOMER RECEIVED:")
        print(customer_result)

        print("\nACTUAL DATABASE STATE:")
        print(database_result)

        print("\nCACHE STATISTICS:")
        print(product_cache.get_stats())

        report = detector.detect(
            observed=customer_result,
            expected=database_result
        )

        if report is not None:

            recorder.record(
                request_id="DETECTOR",
                operation=EventType.STALE_READ,
                product_id=product_id,
                payload={"report": report}
            )

            print("\nSTALE-DATA BUG DETECTED!")

            print("\nSTRUCTURED BUG REPORT:")
            print(json.dumps(report, indent=4))

        else:

            print("\nNO STALE-DATA BUG FOUND")

        # Construct the complete execution trace
        trace = {
            "schema_version": 1,
            "initial_state": initial_state,
            "events": recorder.to_list(),
            "bug_report": report
        }

        return trace

    finally:

        print("\nRestoring original product price")

        if not update_price(
            product_id,
            original["price"]
        ):

            raise RuntimeError("Product restoration failed")


def run_simulation():

    # Preserve compatibility with Day 2 tests
    trace = run_recorded_simulation()

    return trace["bug_report"]


if __name__ == "__main__":

    trace = run_recorded_simulation()

    print("\nCAPTURED INITIAL STATE:")

    print(
        json.dumps(
            trace["initial_state"],
            indent=4
        )
    )

    print("\nRECORDED EXECUTION TRACE:")

    for event in trace["events"]:

        print(
            f"{event['sequence']:02d} | "
            f"{event['request_id']:10s} | "
            f"{event['operation']:18s} | "
            f"Product {event['product_id']}"
        )

    print("\nTotal events:", len(trace["events"]))