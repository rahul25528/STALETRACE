from backend.lru_cache import LRUCache
from backend.db import get_product
product_cache = LRUCache(capacity=2)


def fetch_product(product_id):

    # Check the cache first
    product = product_cache.get(product_id)

    if product is not None:
        print(f"CACHE HIT: Product {product_id}")
        return product

    # Retrieve from MySQL
    print(f"CACHE MISS: Product {product_id}")

    product = get_product(product_id)

    # Store in cache if product exists
    if product is not None:
        product_cache.put(product_id, product)

    return product


if __name__ == "__main__":

    requests = [1, 2, 1, 3, 2]

    for product_id in requests:

        print(f"\nRequesting Product {product_id}")

        print(fetch_product(product_id))

        print("Cache order:", product_cache.get_keys())

    print("\nFinal cache statistics:")
    print(product_cache.get_stats())