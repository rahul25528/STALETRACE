from backend.cache import Cache


def test_cache_put_and_get():
    cache = Cache()

    cache.put(1, "Smartphone")

    assert cache.get(1) == "Smartphone"


def test_cache_miss():
    cache = Cache()

    assert cache.get(99) is None


def test_cache_update():
    cache = Cache()

    cache.put(1, 50000)
    cache.put(1, 40000)

    assert cache.get(1) == 40000


def test_cache_delete():
    cache = Cache()

    cache.put(1, "Smartphone")
    cache.delete(1)

    assert cache.get(1) is None


def test_cache_clear():
    cache = Cache()

    cache.put(1, "Smartphone")
    cache.put(2, "Laptop")

    cache.clear()

    assert cache.get_stats()["size"] == 0


def test_cache_statistics():
    cache = Cache()

    cache.put(1, "Smartphone")

    cache.get(1)
    cache.get(1)
    cache.get(2)

    stats = cache.get_stats()

    assert stats["hits"] == 2
    assert stats["misses"] == 1
    assert stats["size"] == 1
    assert stats["hit_rate"] == 66.67


def test_cache_data_isolation():
    cache = Cache()

    product = {
        "price": 50000,
        "version": 1
    }

    cache.put(1, product)

    product["price"] = 40000
    product["version"] = 2

    cached_product = cache.get(1)

    assert cached_product["price"] == 50000
    assert cached_product["version"] == 1

    cached_product["price"] = 30000

    assert cache.get(1)["price"] == 50000