from backend.product_service import (
    fetch_product,
    update_price,
    product_cache
)


def run_demo():

    print("\nSTEP 1: Fetch original product")

    original = fetch_product(1)

    if original is None:
        raise RuntimeError("Sample product is missing")

    print(original)

    print("\nSTEP 2: Fetch from cache")

    print(fetch_product(1))

    try:

        print("\nSTEP 3: Update product price")

        assert update_price(1, 40000)

        print("\nSTEP 4: Check cache")

        print("Cache keys:", product_cache.get_keys())

        print("\nSTEP 5: Fetch updated product")

        updated = fetch_product(1)

        print(updated)

        assert updated["price"] == 40000

        assert (
            updated["version"]
            == original["version"] + 1
        )

        print("\nVALIDATION SUCCESSFUL")

        print("\nCache statistics:")

        print(product_cache.get_stats())

    finally:

        # Restore the original sample price
        update_price(1, original["price"])


if __name__ == "__main__":

    run_demo()