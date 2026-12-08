from backend.db import get_product, update_product_price
from backend.lru_cache import LRUCache


product_cache = LRUCache(capacity=2)


def fetch_product(product_id, *, after_db_read=None):

    # Check cache first
    product = product_cache.get(product_id)

    if product is not None:

        print(f"CACHE HIT: Product {product_id}")

        return product

    # Retrieve from MySQL
    print(f"CACHE MISS: Product {product_id}")

    product = get_product(product_id)

    if product is not None:

        # Controlled execution hook
        if after_db_read is not None:
            after_db_read()

        # Store retrieved product in cache
        product_cache.put(product_id, product)

    return product


def update_price(product_id, new_price):

    updated = update_product_price(
        product_id,
        new_price
    )

    if not updated:

        print(f"PRODUCT NOT FOUND: {product_id}")

        return False

    product_cache.delete(product_id)

    print(f"DATABASE UPDATED: Product {product_id}")
    print(f"CACHE INVALIDATED: Product {product_id}")

    return True


if __name__ == "__main__":

    requests = [1, 2, 1, 3, 2]

    for product_id in requests:

        print(f"\nRequesting Product {product_id}")

        print(fetch_product(product_id))

        print("Cache order:", product_cache.get_keys())

    print("\nFinal cache statistics:")

    print(product_cache.get_stats())