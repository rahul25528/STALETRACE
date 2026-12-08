from backend.db import get_product, update_product_price
from backend.lru_cache import LRUCache
from backend.event import EventType


product_cache = LRUCache(capacity=2)


def record_event(
    recorder,
    request_id,
    operation,
    product_id,
    payload=None
):

    if recorder is not None:

        recorder.record(
            request_id=request_id,
            operation=operation,
            product_id=product_id,
            payload=payload
        )


def fetch_product(
    product_id,
    *,
    after_db_read=None,
    recorder=None,
    request_id="anonymous"
):

    record_event(
        recorder,
        request_id,
        EventType.REQUEST_START,
        product_id,
        {"action": "FETCH"}
    )

    # Check cache first
    product = product_cache.get(product_id)

    if product is not None:

        print(f"CACHE HIT: Product {product_id}")

        record_event(
            recorder,
            request_id,
            EventType.CACHE_HIT,
            product_id,
            {"product": product}
        )

    else:

        print(f"CACHE MISS: Product {product_id}")

        record_event(
            recorder,
            request_id,
            EventType.CACHE_MISS,
            product_id
        )

        # Retrieve product from MySQL
        product = get_product(product_id)

        record_event(
            recorder,
            request_id,
            EventType.DB_READ,
            product_id,
            {"product": product}
        )

        if product is not None:

            # Controlled execution hook
            if after_db_read is not None:
                after_db_read()

            product_cache.put(product_id, product)

            record_event(
                recorder,
                request_id,
                EventType.CACHE_WRITE,
                product_id,
                {"product": product}
            )

    record_event(
        recorder,
        request_id,
        EventType.REQUEST_END,
        product_id,
        {"product": product}
    )

    return product


def update_price(
    product_id,
    new_price,
    *,
    recorder=None,
    request_id="anonymous"
):

    record_event(
        recorder,
        request_id,
        EventType.REQUEST_START,
        product_id,
        {
            "action": "UPDATE_PRICE",
            "new_price": new_price
        }
    )

    updated = update_product_price(
        product_id,
        new_price
    )

    if not updated:

        print(f"PRODUCT NOT FOUND: {product_id}")

        record_event(
            recorder,
            request_id,
            EventType.REQUEST_END,
            product_id,
            {"updated": False}
        )

        return False

    if recorder is not None:

        updated_product = get_product(product_id)

        record_event(
            recorder,
            request_id,
            EventType.DB_UPDATE,
            product_id,
            {
                "new_price": new_price,
                "product": updated_product
            }
        )

    # Invalidate cached product
    product_cache.delete(product_id)

    record_event(
        recorder,
        request_id,
        EventType.CACHE_INVALIDATE,
        product_id
    )

    print(f"DATABASE UPDATED: Product {product_id}")
    print(f"CACHE INVALIDATED: Product {product_id}")

    record_event(
        recorder,
        request_id,
        EventType.REQUEST_END,
        product_id,
        {"updated": True}
    )

    return True


if __name__ == "__main__":

    requests = [1, 2, 1, 3, 2]

    for product_id in requests:

        print(f"\nRequesting Product {product_id}")

        print(fetch_product(product_id))

        print("Cache order:", product_cache.get_keys())

    print("\nFinal cache statistics:")

    print(product_cache.get_stats())