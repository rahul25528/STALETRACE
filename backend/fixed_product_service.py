from threading import Lock

from backend.db import get_product, update_product_price
from backend.lru_cache import LRUCache


product_cache = LRUCache(capacity=2)

# Track the generation of each product
product_generations = {}

# Protect generation checks and cache operations
service_lock = Lock()


def fetch_product(product_id, *, after_db_read=None):

    # Step 1: Check cache and capture current generation
    with service_lock:

        product = product_cache.get(product_id)

        if product is not None:

            print(f"CACHE HIT: Product {product_id}")

            return product

        read_generation = product_generations.get(
            product_id, 0
        )

    print(f"CACHE MISS: Product {product_id}")

    # Step 2: Fetch product from database
    product = get_product(product_id)

    if product is None:
        return None

    # Step 3: Allow another request to update the product
    if after_db_read is not None:
        after_db_read()

    # Step 4: Validate generation before cache insertion
    with service_lock:

        current_generation = product_generations.get(
            product_id, 0
        )

        if read_generation == current_generation:

            product_cache.put(product_id, product)

            print(f"CACHE WRITE: Product {product_id}")

        else:

            print(
                f"STALE CACHE WRITE PREVENTED: "
                f"Product {product_id}"
            )

            print(
                f"Read generation: {read_generation}, "
                f"Current generation: {current_generation}"
            )

    return product


def update_price(product_id, new_price):

    with service_lock:

        # Step 1: Update database
        updated = update_product_price(
            product_id,
            new_price
        )

        if not updated:

            print(f"PRODUCT NOT FOUND: {product_id}")

            return False

        # Step 2: Increase product generation
        product_generations[product_id] = (
            product_generations.get(product_id, 0) + 1
        )

        # Step 3: Invalidate cached product
        product_cache.delete(product_id)

        print(f"DATABASE UPDATED: Product {product_id}")

        print(f"CACHE INVALIDATED: Product {product_id}")

        print(
            f"NEW GENERATION: "
            f"{product_generations[product_id]}"
        )

        return True